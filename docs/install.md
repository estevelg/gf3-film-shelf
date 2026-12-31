# Installation

> [!CAUTION]
> **This can permanently break your camera, and I accept no responsibility if it does.** Read the [disclaimer](../DISCLAIMER.md) and the whole [recovery guide](recovery.md) before you start.

## How it goes

You flash three small files, one at a time, and check the camera after each one. The first two add nothing you can see. They're there so that a mistake shows up before the menu goes in.

| Step | File | What it adds | What you should notice | Risk |
|---|---|---|---|---|
| 1 | `neutral.bin` | Code that does nothing, in an empty part of the memory | Nothing | Low |
| 2 | `hook.bin` | A 12-byte change that makes Q.MENU call that code | Nothing | **Highest** |
| 3 | `menu.bin` | The film shelf, replacing the code from step 1 | Holding Q.MENU opens the shelf | Medium |

**Never change the order.** After step 2, Q.MENU jumps to the code from step 1. If that code isn't there, the camera will hang.

## What you need

- A Panasonic **DMC-GF3** with firmware **1.2**. Check the version in the camera's setup menu. If it shows another version, stop. Updating is a separate official procedure with its own risk.
- A **fully charged battery** before every step. The camera doesn't warn you about a low battery in this mode.
- An SD card that works in the camera, and a card reader.
- A computer within reach until the end, in case you need the recovery file.
- Python 3.8 or newer on that computer.
- The five files from the next section.

## Build the files

The files contain parts of Panasonic's firmware, so they aren't included here. A small program builds them on your computer. **It never touches the camera, and it only writes to one new folder.**

1. Download this repository.
2. Download the official firmware 1.2 from [Panasonic's DMC-GF3 page](https://av.jpn.support.panasonic.com/support/global/cs/dsc/download/fts/dl/gf3.html). Read its [licence agreement](https://av.jpn.support.panasonic.com/support/global/cs/dsc/download/license.html) first: it doesn't allow modifying the firmware. See the [disclaimer](../DISCLAIMER.md). Choose `GF3__V12.zip`, listed for Mac; it works on any system. Unzip it to get `GF3__V12.bin`.
3. Download `lumix_fw_tool.mjs` from [lumix-gf3-firmware-tools](https://github.com/ocf-archive/lumix-gf3-firmware-tools). The program only reads it, to find the key that opens the firmware file.
4. Put both files in the `tools` folder, open a terminal there and run:

   ```bash
   python3 build_files.py GF3__V12.bin --tool lumix_fw_tool.mjs
   ```

   On Windows, use `py` instead of `python3`.

The results go into a new folder, `gf3-files`. The program checks that your firmware is exactly the official one and that all five results are identical to the reviewed files. **If anything differs, it stops and that folder doesn't appear.** If you find a folder called `gf3-files.partial`, the program was interrupted. Delete it, don't use its files, and run the program again. Don't try to work around that.

| File | SHA-256 |
|---|---|
| `neutral.bin` | `b65addc6d1ed765d562abbf67f268a2b3853d912fa4366e41765034d4d733330` |
| `hook.bin` | `abce65c15ab6b8501d14579f45874c7d81ac909a82ab4f535294195a41a23f25` |
| `menu.bin` | `0528d47608ddbff7a140f030d2c5822bce6ba8f257921177410851477036a6ef` |
| `restore-hook.bin` | `47a0c36a76e5e74511bfc2f1ce805e94d92e1ad003a37c4fc5a7313b46cf985e` |
| `GF3LOOKS.BIN` | `5b2693a32a19cd339c67a8a8b1300be11e674fe90501a3b654ef774897eb20d9` |

These are the checksums the program prints. The first four files are the same size (132,608 bytes) and all have the same name on the card. **The SHA-256 is the only way to tell them apart.**

## Before you start

1. Copy your photos from the card to the computer. If you format the card, do it in the camera, not on the computer.
2. Make sure none of these files are on the card: `GF3.upd`, `GF3E.upd`, `GF3.AHX`, `GF3E.AHX`, `ESFFFFFF.BIN`, `GF3__V12.bin`, `GF3LOOKS.BIN`.
3. Without a card in the camera, check that Q.MENU opens normally.
4. Practise A below with `restore-hook.bin`, then delete it from the card.

## A. Put an update file on the card

1. Copy **one** file to the top level of the card and name it exactly `GF3.upd`. Use a command, because Windows and macOS can hide the real ending and leave you with `GF3.upd.bin`, which the camera ignores. Run it in the `tools` folder and change `neutral.bin` to the file for your step.

   macOS:

   ```bash
   cp -X gf3-files/neutral.bin /Volumes/CARD/GF3.upd
   ```

   Linux:

   ```bash
   cp gf3-files/neutral.bin /media/$USER/CARD/GF3.upd
   ```

   Windows PowerShell, if the card is drive `E:`:

   ```powershell
   Copy-Item gf3-files\neutral.bin E:\GF3.upd
   ```

   Replace `CARD` with the name of your card. Ignore a file called `._GF3.upd` if macOS adds one.
2. Eject the card, take it out and put it back in. This makes sure you check what is really on the card.
3. Check its SHA-256 on the card.

   macOS:

   ```bash
   shasum -a 256 /Volumes/CARD/GF3.upd
   ```

   Linux (the path depends on your system):

   ```bash
   sha256sum /media/$USER/CARD/GF3.upd
   ```

   Windows PowerShell, if the card is drive `E:`:

   ```powershell
   Get-FileHash E:\GF3.upd -Algorithm SHA256
   ```

4. Compare **every character** with the table row **for the file this step asks for**. A match with another row means you copied the wrong file. If it differs, or the command gives an error, don't use the card.
5. Eject the card before you remove it. Do this every time you copy or delete a file on it.

## B. Flash it

**▲ is the first key you press and the last one you release.** If only PLAYBACK and Q.MENU are held, the camera can enter a service mode.

1. Switch the camera off. Insert the full battery and the card. Film the process with your phone if you can.
2. Press and hold **▲** firmly, without touching the other arrows. Then hold **Q.MENU** and **PLAYBACK** too, and switch the camera on.
3. Count to 12 without releasing anything.
4. Look at the camera:

| What you see | What it means | What to do |
|---|---|---|
| **Black screen** | It accepted the file | Release PLAYBACK, then Q.MENU. Release ▲ when the camera starts, or after 1 minute |
| About 6 flashes of the camera's light, then it starts | It probably rejected the file | Release PLAYBACK, Q.MENU, ▲. Don't repeat, and don't go on to the next step. In step 2, remove the battery before you move the switch to OFF. Check the file |
| It starts straight away, with no flashes | It didn't read the keys | Release PLAYBACK, Q.MENU, ▲, switch off and try again, up to 5 times in total. After 5 tries, stop. If the screen looks strange, don't try again |
| Black for a few seconds, then it starts while you still hold the keys | It may have written the file | Release PLAYBACK, Q.MENU, ▲. Don't repeat, and don't go on to the next step. Remove the battery, then switch to OFF |
| It stays off after you release the keys | Unclear | Wait the full 5 minutes. In steps 1 and 3, switch on once without holding any keys. **In step 1, stop there even if it starts:** don't repeat the step and don't go on to step 2. In step 2, don't switch it on: go to [Recovery](recovery.md) |
| A strange menu | Service mode | Choose nothing. Remove the battery, then switch to OFF. Don't go on |

5. After you release PLAYBACK, **don't touch the battery, the card or the power switch for up to 5 minutes**. If the camera starts normally before that, it has finished.

If it is still black after 5 minutes, follow the "It stays off" row above. If it still doesn't start, go to [Recovery](recovery.md). If you aren't sure whether it wrote the file, **don't repeat it**.

## Step 1: neutral code

1. Put `neutral.bin` on the card (A) and flash it (B).
2. Switch off and delete `GF3.upd` from the card.
3. Check that everything works as before: live view, Q.MENU, menus, playback, taking a photo, switching off and on.

**Go on to step 2 only if all three are true:** you saw the black screen in part B, the camera started **by itself after you released PLAYBACK**, and everything works as before. If it flashed, started while you still held PLAYBACK, or only started because you switched it on again, that doesn't count.

With any other result, or if the camera didn't read the keys after 5 tries, stop here. The camera would look normal even if nothing had been written, and step 2 would then make Q.MENU hang. Step 1 is also your only sign that the recovery mode works on your camera.

## Step 2: the hook

This is the dangerous step. If the power fails while it writes, the camera will almost certainly not start normally.

Before you continue, accept that:

- you can't confirm that step 1 was written correctly;
- recovery has never been tried on a real camera with this block damaged;
- removing the hook later carries this same risk.

After this step you can't tell whether the hook was written until step 3.

1. Charge the battery **again**, until it is full.
2. Put `hook.bin` on the card (A) and flash it (B).
3. If the camera starts and the screen looks right, switch it off and take the card out.
4. **Before you do anything else**, put `restore-hook.bin` on the card (A). Keep the card out of the camera.
5. Switch on **without a card** and open Q.MENU. Move through every setting, then check the menus and playback. Hold Q.MENU too: nothing new should open. Everything should look as it always did.
6. Switch off, delete `GF3.upd` from the card and put the card in. Take a photo, look at it, and switch the camera off and on.

If the camera doesn't start, or a menu hangs or looks wrong, **don't keep trying it and don't switch it off**. If it is black, wait 5 minutes. Then remove the battery, and only then move the switch to OFF. Go to [Recovery](recovery.md).

Use the camera normally for a few days before step 3, and keep the restore file at hand.

> [!WARNING]
> From now on, never erase the memory block that holds the neutral code or the menu (`0x40ac0000`).

## Step 3: the film shelf

1. Charge the battery until it is full. Put `menu.bin` on the card (A) and flash it (B).
2. When the camera starts, switch it off without pressing anything else.
3. Put `neutral.bin` on the card (A). Keep the card out of the camera for the first test: this file is your way back.

Now test it in this order. If something fails, stop, and don't flash `menu.bin` again. If the camera otherwise works normally, you can switch it off as usual and look at [Troubleshooting](#troubleshooting).

If the write was interrupted, or the camera hangs, restarts by itself or shows a menu that looks wrong, **don't open Q.MENU to test it and don't switch it off**. If it is black, wait 5 minutes. Then remove the battery, and only then move the switch to OFF. Go to [Recovery](recovery.md).

**Before you hold Q.MENU, wait until the card light has gone out.** A photo that is still being processed could come out with the roll you're looking at.

1. **With no card.** Open Q.MENU, move through every setting and close it. Then hold Q.MENU for 2–3 seconds: nothing new should open. Then switch off, delete `GF3.upd` from the card, put the card in and try again. Still nothing new should open. Check the menus and playback, and take a photo.
2. **With the looks.** Switch off and take the card out. Copy `GF3LOOKS.BIN` to the top level of the card, check its SHA-256 and put the card back. Switch on and hold Q.MENU for 2–3 seconds from live view. The normal Q.MENU appears first, then the shelf should open on "No film", with normal colours. If it doesn't, close the Q.MENU and try twice more, then stop.
3. **Browse.** Move through the rolls with the arrows, as far as a black and white one. The live view should change with each roll.
4. **Leave without loading.** From a black and white roll, press Q.MENU. The normal colours should come back. Take a photo: it should have no look.
5. **Load a look.** Choose a colour roll with MENU/SET. The look should stay. Take a photo.
6. **Leave another way.** Open the shelf again, move to a black and white roll and half-press the shutter button. The shelf should close and the roll from test 5 should come back. Take a photo: it should have that roll's look. Do the same again, leaving with the playback button and then by changing the shooting mode.
7. **Go back.** Load "No film" and take a photo. The colours should be normal again. The next time you hold Q.MENU, the shelf opens on your last roll and shows its colour, even though it isn't loaded. That's normal.
8. **Switch off and on.** Load a roll first. The camera should start without a look. If the look is still there, remove the battery and stop.
9. **Change the language.** First take a photo of the camera's language menu with your phone, so you can find your way back. Switch the camera to another language and hold Q.MENU. The first item should say "No film" or its translation: "Sin película", "Sans film", "Ohne Film" or "Senza pellicola". Then change it back.

## Updating the looks

Copy the new `GF3LOOKS.BIN` over the old one on the card. There's nothing to flash. If you format the card, the file goes too, so copy it again afterwards.

## Troubleshooting

| Problem | Try this |
|---|---|
| Holding Q.MENU only opens the normal menu | Check that `GF3LOOKS.BIN` is at the top level of the card, with exactly that name. Start from live view and hold for 2–3 seconds |
| Red "FILE DAMAGED" label, or the same in your language | The looks file is damaged or has no valid looks. Copy it again |
| A look stays on the screen that you didn't load | Hold Q.MENU and leave with Q.MENU. If it's still there, remove the battery |
| Strange colours after loading a look | Remove the battery. That clears the look |
| The menu is in English but your camera isn't | It only knows English, Spanish, French, German and Italian |
| Anything else | See [Recovery](recovery.md) |
