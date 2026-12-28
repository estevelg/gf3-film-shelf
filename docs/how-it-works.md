# How it works

You don't need any of this to use the mod. The addresses are for GF3 firmware 1.2 and come from reading the [decompiled firmware](https://github.com/ocf-archive/lumix-gf3-firmware-tools) and running parts of it in an emulator.

## The three pieces

| Piece | Where | Size |
|---|---|---|
| Hook | Three entries in a table at `0x402e3248`, which the camera reads when it draws the Q.MENU | 9 bytes |
| Menu and loader | `0x40ac0000`, a block that is empty in the official firmware | 62,020 of 131,072 bytes |
| Looks | `GF3LOOKS.BIN` on the SD card | 16,160 bytes for 63 looks |

The hook file changes one more address, which connects the shelf's drawing code to an unused screen layout. That adds 3 bytes, so 12 change in total.

## Opening the shelf

The hook runs whenever the camera draws the Q.MENU, and on some other menu screens that share the same table. On those it does nothing. In the Q.MENU, if the button is down, it starts a short timer. If the button is still down when the timer ends, the loader looks for `GF3LOOKS.BIN` on the card. When the file is there, the Q.MENU closes and the shelf opens. When it isn't, nothing changes.

The menu reads the camera's language setting each time it draws, so it follows whatever you've chosen.

## Checking the file

First the loader checks the size, signature, version and two checksums. Then it goes through every look and makes sure that each value it uses is in range. A bad look is skipped. If none are valid, the shelf shows a red warning and the factory colour stays.

## Changing the colour

The camera builds a record of colour settings from its current photo style. That record points to tables with the tone curve, the colour matrices and the hue sectors.

When you move to a roll, the mod copies its tables to memory and makes the record point to them. MENU/SET keeps that look. Any other way out puts the previous one back.

The first time a roll is shown, the mod also patches 6 bytes of code **in RAM**. Nothing is written to permanent memory when you choose a look, so it disappears when the camera switches off.

## The colour maths

**Tone curve.** It has 28 segments and works separately on red, green and blue. Linear light from 0 to 16,384 goes in, and a value from 0 to 512 comes out.

**Colour matrix.** It works on the differences from green:

```text
Cr = gCr/128 × [ (R−G) − cCr/256 × (B−G) ]
Cb = gCb/128 × [ (B−G) − cCb/256 × (R−G) ]
```

There are two matrices, one for warm light and one for daylight. Each value also has two halves, one for positive and one for negative colours. I still don't know which half is which, so the looks use the same value for both.

**From LUT to camera.** The fitting program minimises the visible difference between the LUT and a model of these controls. The result is then combined with the camera's Standard style, because the new tables replace the factory ones and have to do both jobs.

My first version burned out the highlights of some films, mostly black and white ones. Neutral greys carried too little weight in the fit. Giving them more in nine of the looks fixed it.

## Building the files

I can't share the update files, because part of what's in them belongs to Panasonic. `tools/payload.json` holds this project's own code and data, with gaps where Panasonic's bytes go. `tools/build_files.py` fills the gaps from your firmware file:

- the 128 KB block that the hook changes, and its original copy for recovery;
- the canister lettering, which it scales from the camera's own font;
- the hue sectors of the Standard style, used in every look;
- the Standard tone curve, which one look (L.Monochrome D) uses unchanged;
- the 6 bytes of code that the mod expects to find before patching them in RAM.

It saves nothing unless every result matches the SHA-256 of the reviewed file.

## What was done to lower the risk

- The mod stays away from the start-up code, the recovery code and the calibration data.
- The delicate block is written once. Menu updates only rewrite the block that used to be empty.
- Every update file first ran through the camera's real updater code in an emulator. Each one erased only its own block.
- A separate AI agent reviewed the code and files before anything reached the camera. That's still AI checking AI, with no human expert involved.

It's still a risky thing to do to a camera. See the [disclaimer](../DISCLAIMER.md).

## What I still don't know

- The units of the 12 hue sectors.
- Which half of each matrix value is for positive colours.
- How to shift the white balance reliably.
