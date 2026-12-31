# Recovery and removal

> [!CAUTION]
> **Recovery is not guaranteed.** The recovery mode is part of the camera's own firmware, not a separate protected chip. If that part is damaged, only a repair centre can help.

Read this **before** installing. [Build the files](install.md#build-the-files) first, and keep `neutral.bin` and `restore-hook.bin` ready on your computer.

## Before you touch anything

1. **A black screen doesn't mean the camera is dead.** It may still be writing. Wait 5 minutes from the moment you released PLAYBACK, without touching the switch, battery or card.
2. **Then remove the battery without switching the camera off first**, and only afterwards move the switch to OFF. Switching off can make a faulty camera save bad settings.
3. **Don't keep switching it on to see if it works.** Find your case below first.

## What to flash

| What happened | What to do |
|---|---|
| **Step 1:** anything odd, it was interrupted, or the camera only started after you switched it on again | Flash nothing. Don't go on to step 2 |
| **Step 2:** it was interrupted, doesn't start, restarts by itself or the screen looks wrong | Flash **`restore-hook.bin`** |
| **Step 2:** the screen stayed black for the full 5 minutes and nothing interrupted it, but you switched the camera on again anyway, and now everything works | Flash nothing while it keeps working. You can't tell whether the hook was written, so don't repeat step 2 and don't go on to step 3. Remove the battery, then move the switch to OFF, and delete `GF3.upd` from the card. If the camera later hangs, doesn't start or looks wrong, flash **`restore-hook.bin`**. If you haven't switched it on again, don't do it to find out: use the row above |
| **Step 2:** it starts, but Q.MENU or another menu hangs, even days later | Flash **`restore-hook.bin`** |
| **Step 3:** it was interrupted, hangs, restarts or a menu looks wrong | Flash **`neutral.bin`**. If it was interrupted, flash it directly: don't open Q.MENU to test first. If that doesn't fix it, flash `restore-hook.bin` |
| **Step 3:** the camera doesn't start | Flash nothing. Leave the battery out. I don't expect this to happen, and I have no tested answer for it |
| A look stays on the screen that you didn't load | Hold Q.MENU and leave with Q.MENU. If it's still there, remove the battery |
| Strange colours after loading a look | Remove the battery. If they come back without a look loaded, flash `neutral.bin` |
| A **recovery** file was interrupted | Flash the same file again |

**Don't flash a file that empties the block at `0x40ac0000`.** While the hook is installed, that would make Q.MENU hang the camera.

**Don't flash the full official firmware as a recovery file.** It rewrites the start-up and recovery code too. It has never been tested here, and a power cut could leave the camera beyond repair.

## How to flash a recovery file

1. Remove the battery, move the switch to OFF and take the card out. If the camera works normally and you are only removing the mod, switch it off normally first.
2. Charge the battery **outside the camera** until it is full.
3. Put the recovery file on the card as `GF3.upd` and check its SHA-256, as in [part A of the installation](install.md#a-put-an-update-file-on-the-card).
4. Insert the card and the battery, with the switch still at OFF.
5. Hold **▲** first, then **Q.MENU** and **PLAYBACK**, and switch on. Count to 12.
6. If you see about 6 flashes, the file was probably rejected. Release PLAYBACK, Q.MENU and ▲, remove the battery, move the switch to OFF and check the file.

   **If it starts straight away, with no black screen,** it didn't read the keys and nothing was written. Don't open Q.MENU. Release the keys, remove the battery, move the switch to OFF and repeat from step 4, up to 5 times in total.

   **If a strange menu appears,** choose nothing. Remove the battery, then move the switch to OFF.

7. Otherwise release PLAYBACK, then Q.MENU. Release ▲ when the camera starts, or after 1 minute. Wait up to 5 minutes.
8. **If it starts and the screen looks right**, switch it off and delete `GF3.upd` from the card. Then check live view, Q.MENU, the menus, playback and a photo. If something is still wrong, don't flash the same file again. Remove the battery, move the switch to OFF and go back to the table above.
9. **If it doesn't start**, it may not have read the keys. Remove the battery, move the switch to OFF and repeat from step 4, up to 5 times in total.

On a camera that no longer starts, a black screen tells you nothing. It looks the same whether the camera is writing or never read the keys.

If the card or the reader fails, leave the battery out until you have another one ready and checked.

If five attempts fail, leave the battery out. The remaining options are a repair centre or someone who can reprogram the memory chip directly.

## Removing the mod

**To stop using it**, delete `GF3LOOKS.BIN` from the card. The shelf no longer opens. This is by far the safest way.

**To remove only the menu**, flash `neutral.bin`. Q.MENU goes back to normal.

**To remove everything**, flash `restore-hook.bin` directly, without flashing `neutral.bin` first:

1. Use a full battery and follow the same rules. **This has the same risk as step 2 of the installation.**
2. If the shelf worked before, put `GF3LOOKS.BIN` on the card and hold Q.MENU for 2–3 seconds. If it no longer opens after three tries, the hook is probably gone. This tells you nothing if you had already flashed `neutral.bin` or never did step 3.
3. Check the menus, playback and a photo, then delete `GF3.upd` and `GF3LOOKS.BIN`.

The mod's code stays in a part of the memory that was empty, but nothing calls it. Leave it there.

## What has been tested

| | On a real camera | In simulation |
|---|---|---|
| The recovery mode accepts a small partial file and writes it | Yes | Yes |
| It rejects an invalid file and starts normally | Yes | Yes |
| Restoring a different block to its original contents | Yes | Yes |
| Flashing `neutral.bin` | Yes, but not over the menu | Yes, also over the menu |
| Flashing `menu.bin` | Yes, over the previous version of the menu. Over `neutral.bin`, as in step 3, only an earlier version has been flashed | Yes |
| Flashing `restore-hook.bin` | **No** | Yes |
| Recovering a camera that doesn't start | **No** | Yes |

## What can't be fixed with this guide

- Damage to the camera's start-up code or to the recovery mode itself. The mod doesn't write to either.
- A memory chip that fails, or writes to the wrong place.
- A power cut during a **full** official firmware update.
