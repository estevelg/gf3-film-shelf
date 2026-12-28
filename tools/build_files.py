#!/usr/bin/env python3
"""Build the GF3 Film Shelf files from your own copy of Panasonic's firmware 1.2.

It never touches a camera, and it only writes to the new folder you choose. It needs Python 3.8 or newer and nothing else.

    python3 build_files.py GF3__V12.bin --tool lumix_fw_tool.mjs

GF3__V12.bin          Panasonic's official firmware 1.2 for the DMC-GF3
lumix_fw_tool.mjs     from https://github.com/ocf-archive/lumix-gf3-firmware-tools
                      (only read, to find the decryption key; it is not run)

A firmware file already decrypted with that tool also works, without --tool.

payload.json holds this project's own code and data. Everything that belongs to Panasonic
is left out of it and is copied from your firmware file. Nothing is written unless all five
results are identical, byte for byte, to the files that were reviewed.
"""
import argparse
import base64
import hashlib
import json
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OFFICIAL = '5c7b235d5b55c95d8e6a6db1b24dd2f4013bc46e611aa1bf38b60ee45b875124'
DECRYPTED = 'a0ef6af599f7557606b1c9cbe5324d496f84273c09617eb3e6cd875390e66ec0'
IMAGE_SIZE = 15599104

# the reviewed files; nothing else is ever saved
EXPECTED = {
    'neutral.bin': 'b65addc6d1ed765d562abbf67f268a2b3853d912fa4366e41765034d4d733330',
    'hook.bin': 'abce65c15ab6b8501d14579f45874c7d81ac909a82ab4f535294195a41a23f25',
    'menu.bin': '0528d47608ddbff7a140f030d2c5822bce6ba8f257921177410851477036a6ef',
    'restore-hook.bin': '47a0c36a76e5e74511bfc2f1ce805e94d92e1ad003a37c4fc5a7313b46cf985e',
    'GF3LOOKS.BIN': '5b2693a32a19cd339c67a8a8b1300be11e674fe90501a3b654ef774897eb20d9',
}

FLASH = 0x40000000      # address of the first program byte
PROGRAM = 0x600         # where the program starts in the firmware file
PAYLOAD = 0x200         # where the encrypted part starts
BLOCK = 0x20000         # the camera erases and writes 128 KB at a time
CODE_BLOCK = 0x40AC0000     # empty in the official firmware
HOOK_BLOCK = 0x402E0000     # tables used to draw the Q.MENU

# address, factory value, new value
HOOK = ((0x402E3248, 0x40176C5D, 0x40AC0040),
        (0x402E324C, 0x40176C61, 0x40AC0080),
        (0x402E3284, 0x40176C99, 0x40AC0000),
        (0x402ED0CC, 0x401A31BC, 0x40AC0100))

FONTS = {24: 0x403FBC2C, 18: 0x404051BC}    # glyph pointer tables, by letter height
LETTERS = ' -0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'
SECTORS = (0x4024113E, 48)      # hue sectors of the Standard photo style


class Problem(Exception):
    pass


def need(ok, message):
    if not ok:
        raise Problem(message)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


# --- AES-128 decryption, only for the blocks that are needed -------------------------------

def _xtime(a):
    return (a << 1) ^ (0x11B if a & 0x80 else 0)


def _mul(a, b):
    r = 0
    while b:
        if b & 1:
            r ^= a
        a, b = _xtime(a), b >> 1
    return r


def _sbox():
    box = [0x63] * 256
    p = q = 1
    while True:
        p ^= _xtime(p)                              # p * 3
        for s in (1, 2, 4):
            q ^= (q << s) & 0xFF
        if q & 0x80:
            q ^= 0x09                               # q / 3
        r = q
        for s in (1, 2, 3, 4):
            r ^= ((q << s) | (q >> (8 - s))) & 0xFF
        box[p] = r ^ 0x63
        if p == 1:
            return box


SBOX = _sbox()
INV = [0] * 256
for _i, _v in enumerate(SBOX):
    INV[_v] = _i
M9, M11, M13, M14 = ([_mul(i, k) for i in range(256)] for k in (9, 11, 13, 14))
UNSHIFT = [(i - 4 * (i % 4)) % 16 for i in range(16)]


class Aes128:
    def __init__(self, key):
        w = [list(key[i:i + 4]) for i in range(0, 16, 4)]
        rcon = 1
        for i in range(4, 44):
            t = w[i - 1]
            if i % 4 == 0:
                t = [SBOX[x] for x in t[1:] + t[:1]]
                t[0] ^= rcon
                rcon = _xtime(rcon)
            w.append([a ^ b for a, b in zip(w[i - 4], t)])
        self.keys = [sum(w[i:i + 4], []) for i in range(0, 44, 4)]

    def decrypt(self, block):
        s = [a ^ b for a, b in zip(block, self.keys[10])]
        for n in range(9, -1, -1):
            k = self.keys[n]
            s = [INV[s[UNSHIFT[i]]] ^ k[i] for i in range(16)]
            if n:
                o = []
                for c in range(0, 16, 4):
                    a, b, d, e = s[c:c + 4]
                    o += [M14[a] ^ M11[b] ^ M13[d] ^ M9[e], M9[a] ^ M14[b] ^ M11[d] ^ M13[e],
                          M13[a] ^ M9[b] ^ M14[d] ^ M11[e], M11[a] ^ M13[b] ^ M9[d] ^ M14[e]]
                s = o
        return bytes(s)


class Firmware:
    """Read bytes of the official program by their address in the camera."""

    def __init__(self, path, tool):
        with open(path, 'rb') as f:
            self.data = f.read(IMAGE_SIZE + 1)
        found = sha256(self.data)
        self.aes = None
        if found == OFFICIAL:
            need(tool, 'this file is encrypted: add --tool with the path to lumix_fw_tool.mjs')
            self.aes = Aes128(find_key(tool))
        else:
            need(found == DECRYPTED, 'this is not the official firmware 1.2 for the DMC-GF3\n'
                 '  expected SHA-256 %s\n  this file        %s' % (OFFICIAL, found))
        self.cache = {}
        need(self.read(FLASH - 0x1FC, 8) == b'program\0', 'the firmware could not be decrypted: wrong key')

    def read(self, address, size):
        start = address - FLASH + PROGRAM
        need(PAYLOAD <= start and start + size <= IMAGE_SIZE, 'address outside the firmware: %#x' % address)
        if not self.aes:
            return self.data[start:start + size]
        first = start & ~15
        out = b''.join(self._block(o) for o in range(first, start + size, 16))
        return out[start - first:start - first + size]

    def _block(self, o):
        if o not in self.cache:
            before = self.data[0x80:0x90] if o == PAYLOAD else self.data[o - 16:o]
            plain = self.aes.decrypt(self.data[o:o + 16])
            self.cache[o] = bytes(a ^ b for a, b in zip(plain, before))
        return self.cache[o]

    def word(self, address):
        return struct.unpack('<I', self.read(address, 4))[0]


def find_key(path):
    with open(path, encoding='utf-8') as f:
        m = re.search(r"\bGF3:\s*'([0-9a-fA-F]{32})'", f.read())
    need(m, 'no GF3 key found in ' + path)
    return bytes.fromhex(m.group(1))


# --- canister lettering, scaled from the camera's own font ----------------------------------

def glyph(fw, size, char):
    a = fw.word(FONTS[size] + 4 * ord(char))
    head = fw.read(a, 5)
    w, h = head[1], head[3]
    need(0 < w <= 32 and h in FONTS, 'unexpected font data')     # the small font's space is 24 high
    stride = (w + 7) >> 3
    bits = fw.read(a + 5, stride * h)
    return w, [[bits[y * stride + (x >> 3)] >> (7 - x % 8) & 1 for x in range(w)] for y in range(h)]


def lettering(fw, size, cap, bold, narrow):
    """One alphabet, scaled to `cap` rows. The same steps as the design mock-up."""
    rows = [y for y, r in enumerate(glyph(fw, size, 'H')[1]) if any(r)]
    top, height = rows[0], rows[-1] + 1 - rows[0]
    widths, images = [], []
    for char in LETTERS:
        w, g = glyph(fw, size, char)
        width = max(2, int(w * cap / height * (0.72 if narrow else 1) + 0.5))
        image = [[0] * (width + bold) for _ in range(cap)]
        for y in range(cap):
            for x in range(width):
                n = 0
                for a in range(4):
                    for b in range(4):
                        n += g[top + int((y + (a + .5) / 4) * height / cap)][int((x + (b + .5) / 4) * w / width)]
                if n > 5:
                    for i in range(bold + 1):
                        image[y][x + i] = 1
        widths.append(width)
        images.append(image)
    stride = (max(len(i[0]) for i in images[1:]) + 7) >> 3
    out = bytes([cap, bold, stride, 0] + widths + [widths[0], int(widths[0] * .6 + .5)])
    for image in images:
        for row in image:
            row = (row + [0] * 32)[:stride * 8]
            out += int(''.join(map(str, row)), 2).to_bytes(stride, 'big')
    return out


# --- the five files ---------------------------------------------------------------------------

def update_file(address, block):
    """Wrap one 128 KB block in the format of the camera's recovery mode."""
    need(len(block) == BLOCK, 'a block must be exactly 128 KB')
    head = bytearray(0x600)

    def put(o, fmt, *v):
        struct.pack_into('<' + fmt, head, o, *v)
    put(0x000, '4s4I', b'UPD', 0x200, 0x101, 0x334647, 0)
    put(0x01C, '2HI2H2I', 0x120, 0x120, 0, 0x1050, 0x1007, 0, 2)
    put(0x038, '2I', 0x200, BLOCK + 0x400)
    put(0x200, '4s', b'GF3')
    put(0x210, '2HI2HI', 0x120, 0x120, 0, 0x1050, 0x1007, 0)
    put(0x220, '4I', 0x200, 0x200, 0x400, BLOCK)
    put(0x400, 'I12s', 1, b'program')
    put(0x410, '3I', 0x400, BLOCK, address - FLASH)
    body = bytes(head[0x200:]) + block
    head[0x40:0x50] = hashlib.md5(body).digest()
    return bytes(head[:0x200]) + body


def fill(data, offset, piece):
    """Put a piece from the firmware into its gap; the gap must be empty."""
    need(offset + len(piece) <= len(data) and not any(data[offset:offset + len(piece)]), 'payload.json is damaged')
    data[offset:offset + len(piece)] = piece


def build(fw, payload):
    blob = {k: bytearray(base64.b64decode(''.join(payload[k]), validate=True)) for k in ('neutral', 'menu', 'looks')}

    need(fw.read(CODE_BLOCK, BLOCK) == b'\xff' * BLOCK, 'the code block should be empty in the firmware')
    original = fw.read(HOOK_BLOCK, BLOCK)
    hook = bytearray(original)
    for address, old, new in HOOK:
        o = address - HOOK_BLOCK
        need(struct.unpack_from('<I', hook, o)[0] == old, 'unexpected value at %#x' % address)
        struct.pack_into('<I', hook, o, new)

    menu = blob['menu']
    for offset, address, size in payload['menu_copies']:
        fill(menu, offset, fw.read(address, size))
    for offset, size, cap, bold, narrow in payload['menu_letters']:
        fill(menu, offset, lettering(fw, size, cap, bold, narrow))

    looks = blob['looks']
    sectors = fw.read(*SECTORS)
    for o in range(32, len(looks), 256):
        fill(looks, o + 160, sectors)
    for offset, address, size in payload['looks_copies']:
        fill(looks, offset, fw.read(address, size))

    def code(data):
        need(len(data) <= BLOCK, 'payload.json is damaged')
        return update_file(CODE_BLOCK, bytes(data) + b'\xff' * (BLOCK - len(data)))
    return {'neutral.bin': code(blob['neutral']),
            'hook.bin': update_file(HOOK_BLOCK, bytes(hook)),
            'menu.bin': code(menu),
            'restore-hook.bin': update_file(HOOK_BLOCK, original),
            'GF3LOOKS.BIN': bytes(looks)}


def main():
    p = argparse.ArgumentParser(description='Build the GF3 Film Shelf files from the official firmware 1.2. '
                                            'It only writes to a new folder.')
    p.add_argument('firmware', help="Panasonic's GF3__V12.bin")
    p.add_argument('--tool', help='lumix_fw_tool.mjs from lumix-gf3-firmware-tools')
    p.add_argument('--out', default='gf3-files', help='new folder for the results (default: gf3-files)')
    a = p.parse_args()
    try:
        need(not os.path.lexists(a.out), '"%s" already exists: delete it or choose another folder with --out' % a.out)
        with open(os.path.join(HERE, 'payload.json'), encoding='utf-8') as f:
            payload = json.load(f)
        print('Reading the firmware...')
        files = build(Firmware(a.firmware, a.tool), payload)
        need(set(files) == set(EXPECTED), 'internal error')
        for name, data in files.items():
            need(sha256(data) == EXPECTED[name], name + ' is not identical to the reviewed file')
        # the final name only appears when all five files are saved and checked
        temp = a.out.rstrip('/\\') + '.partial'
        need(not os.path.lexists(temp), 'an earlier run was interrupted: delete "%s" and try again' % temp)
        os.mkdir(temp)
        for name, data in files.items():
            path = os.path.join(temp, name)
            with open(path, 'xb') as f:
                f.write(data)
            with open(path, 'rb') as f:
                need(sha256(f.read()) == EXPECTED[name], name + ' was not saved correctly')
        os.rename(temp, a.out)
        for name in files:
            print('OK  %s  %s' % (EXPECTED[name], name))
    except (Problem, OSError, ValueError, KeyError, TypeError, struct.error) as e:
        sys.exit('Stopped: %s' % e)
    print('\nAll five files are identical to the reviewed ones. They are in: ' + os.path.abspath(a.out))
    print('Read docs/recovery.md and docs/install.md before you use them.')


if __name__ == '__main__':
    main()
