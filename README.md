# GF3 Film Shelf

**Film looks for the Panasonic Lumix DMC-GF3, picked from a shelf of film canisters on the camera's own screen.**

![The film shelf with a Kodak Portra 400 canister selected](docs/images/shelf-portra-400.png)

My GF3 is from 2011 and had been shut in a drawer. Then I installed [NOVA](https://github.com/frxncyyy/nova) on my GX80, liked its film simulations, and wondered whether the old camera could do something similar. It can, up to a point.

With this mod you hold **Q.MENU** and a shelf of film rolls opens over the live view. There are 63. The colours change as you move from one to the next, and when you load a roll your JPEGs come out with its look.

> [!CAUTION]
> **This is a homemade, vibe-coded hobby project, and it can permanently break your camera.** It rewrites part of the firmware and has only been tested on one GF3: mine. I accept no responsibility for any damage. Read the [disclaimer](DISCLAIMER.md) before you do anything.

> [!NOTE]
> **You won't find any Panasonic firmware here.** You build the files yourself, on your own computer, from the official firmware 1.2 on [Panasonic's DMC-GF3 page](https://av.jpn.support.panasonic.com/support/global/cs/dsc/download/fts/dl/gf3.html). See [Build the files](docs/install.md#build-the-files).

## What you get

- **63 looks**, from Portra and Velvia to Tri-X and Kodachrome. The [full list](docs/films.md) shows how close each one gets.
- **Live colour.** The picture on the screen changes as you browse. If you leave without loading a roll, the look you had before comes back.
- **Looks on the SD card.** They all fit in one 16 KB file, `GF3LOOKS.BIN`. To change them you copy a new file, with no more flashing.
- **Your normal Q.MENU.** A short press still opens it. Only holding the button is new.
- **A "recently used" group** with your last six rolls. The camera forgets it when you switch off.
- **The camera's language**, if that's English, Spanish, French, German or Italian. Any other language gets the menu in English. I've tried all five on the camera.

The chosen look is never saved. Switch the camera off and it wakes up with factory colour. Without the looks file on the card, the shelf doesn't open at all.

| Black and white | Recently used | Damaged looks file |
|---|---|---|
| ![Black and white group](docs/images/shelf-black-and-white.png) | ![Recently used group](docs/images/shelf-recently-used.png) | ![Damaged file warning](docs/images/shelf-damaged-file.png) |

*None of the pictures on this page are photos of the camera. They come from the mod's menu code running in an emulator, with a plain background where the live view would be.*

### Controls

| Key | Action |
|---|---|
| Hold **Q.MENU** for 2–3 seconds, from live view | Open the shelf. The normal Q.MENU shows up first |
| **◀ ▶** | Previous or next roll |
| **▲ ▼** | Change group |
| **MENU/SET** | Load the roll and close |
| **Q.MENU** | Close and keep the look you had |

For factory colour, load "No film", the first item on the shelf.

## The GF3 can't use LUTs

Film looks usually come as **3D LUTs**, big tables that say which colour should come out for every colour that goes in. The GX80 can apply them, which is how NOVA works. I went through the GF3's firmware and the image hardware it drives and found nothing that could do the same.

What the GF3 does have are the simpler controls behind its own photo styles:

| Control | What it changes |
|---|---|
| Tone curve | Contrast, blacks and highlights, in 28 segments |
| Colour matrix | How strong the two colour axes are, and how much one leaks into the other |
| 12 hue sectors | Separate ranges of colour. I never worked out their units, so they stay at the factory values |

### The workaround

So the mod never loads a LUT. A program on my computer takes each film LUT and looks for the GF3 curve and matrix that come closest to it. I convert those numbers to the camera's own units and pack them into `GF3LOOKS.BIN`.

When you pick a roll, the mod checks its values and points the camera at them in place of the factory ones. After that the camera's hardware does the work, exactly as it would for one of Panasonic's photo styles.

### How close does it get?

I fitted 82 looks and kept 63. The figures below are in ΔE 2000, where a difference of about 1 is just visible.

Against the original LUT, the fitted looks are off by 2.2 on average and 3.8 at worst. Thirty of them carry a **~** on the shelf because they're looser approximations.

I also checked that the camera really does what the numbers say. I photographed one indoor scene with two looks and measured ten areas:

| Look | Average difference from the prediction | Worst area | With no look loaded |
|---|---|---|---|
| Kodak Portra 400 | 0.8 | 3.0 | 6.8 |
| Fujifilm Velvia 100 | 1.1 | 3.6 | 5.6 |

The light was warm and the white balance was fixed at 2500 K. The record of the test only says "Velvia". The measurements fit the 100 and are far off for the 50 (8.4 on average), so I'm taking it to be the 100.

This tells you the camera follows its instructions. It says nothing about how a real roll of Portra would have looked.

### What it can't do

- **Copy a LUT exactly.** A curve and a matrix can't shift one narrow range of colours and leave the rest alone.
- **Add grain.** I looked for a grain engine in the firmware and didn't find one.
- **Shift the white balance.** The looks sit on top of whatever white balance the camera is using.

I haven't tested video. I also haven't measured daylight scenes, skin tones, strong greens, blues and reds, black and white looks, or the other 61 rolls.

If you want the technical side, read [How it works](docs/how-it-works.md).

## Will it work on mine?

| | |
|---|---|
| Camera | Panasonic Lumix DMC-GF3 only |
| Firmware | 1.2 only |
| Tested on | One camera |

I don't know whether every regional version of the GF3 uses the same firmware. If Panasonic offers a different firmware file for your region, or you aren't sure, don't continue.

Never use these files on another model or firmware version. The mod depends on exact memory addresses.

## Guides

1. [Disclaimer](DISCLAIMER.md). Start here.
2. [Recovery and removal](docs/recovery.md). Read it **before** you install anything.
3. [Installation](docs/install.md)
4. [Film list](docs/films.md)
5. [How it works](docs/how-it-works.md)

## Credits

- **[lumix-gf3-firmware-tools](https://github.com/ocf-archive/lumix-gf3-firmware-tools)** has the GF3 firmware decrypted and decompiled. **Without that work this mod wouldn't exist.**
- **[NOVA](https://github.com/frxncyyy/nova)**, frxncyyy's mod for the Lumix GX80, is where the film shelf and the selection of films come from.
- **[G'MIC Film LUTs Collection](https://github.com/YahiaAngelo/Film-Luts)**, by Yahia, is the source of most of the colour LUTs.

A few looks have other origins. [Credits](CREDITS.md) lists them all.

## Licence

- **Code, menu, documentation and images:** [MIT with the Commons Clause](LICENSE), the same as NOVA. Use it, change it and share it for free, but don't sell it.
- **Film looks:** they keep the licences of their sources. See [Licence of the film looks](LICENSE-LOOKS.md).
- **Panasonic's firmware** isn't included, and neither licence covers it.

This is an unofficial project. Panasonic, Kodak, Fujifilm, Ilford and the other companies named here have nothing to do with it. Film names only say which look is being approximated.
