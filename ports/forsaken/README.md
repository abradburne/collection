# Forsaken on Pinedra

This experimental port uses the [ForsakenX community engine](https://github.com/ForsakenX/forsaken)
to run Probe Entertainment's 1998 Windows game, published by Acclaim.
The player supplies the PC disc. No game files or engine binaries are included here.

**Draft for review.** Stock Collection releases do not yet include this entry.
The steps below assume a Collection build containing this title and a local
engine build. See the build and licence notes below.

## Prepare the US Windows CD

Use a computer with Python 3.9 or later and `unshield` on PATH, or Python
and Docker. Dump the data track of your own original US PC CD as a raw
2352-byte-per-sector BIN. Only Track 01 is used. The verified file is
216,715,632 bytes with SHA-256
`b333365388e993325a5c885259c0307c53382491925dbd3ad378458ad8b8e509`.
Other pressings, a cooked ISO, console discs and the remaster are unsupported.

From the repository root, substitute the path to your BIN. Choose a new
output directory. Keep your original disc image on the computer.

```sh
python3 ports/forsaken/prepare-disc.py "/path/to/Track 01.bin" forsaken-us
```

The tool checks the image before extracting anything, combines the level
files with the installed assets from DATA1.CAB and generates the level lists.
Copy **the entire forsaken-us folder** into the MiSTer's install folder.
Keep the marker and all of data together. The default layout is

```text
/media/fat/pinedra/install/forsaken-us/
    forsaken-us.id
    data/
        bgobjects/
        enemies.txt
        levels/          (31 map folders plus mission.dat, battle.dat, levels.dat and splash.dat)
        models/
        offsets/
        pictures/
        sound/
        splash/
        statsmessages.txt
        textures/
```

Leave the raw BIN, CUE, audio tracks, CAB and ZIP on the computer.
The prepared folder contains 3,654 files. Wait for the transfer to finish.
Select **Games → Forsaken → Install game files**, then **Launch**.
Collection places the marker and data under `/media/fat/games/pinedra/forsaken/`
by default. A storage override in Collection changes that location. On first
launch the game creates configs, pilots, savegame and logs there. Keep these
when updating. The tile comes from your installed data/pictures/s640x480.bmp.

## Play

Select **Single Player → Start**, then highlight **Start** below the level
name and confirm. Selecting the name opens the preview. Back closes it.
Map both sticks to MiSTer's first gamepad and press a button to assign it.

| Action | Controller | Keyboard and mouse |
| --- | --- | --- |
| Move and strafe | Left stick | WASD |
| Aim | Right stick | Mouse or arrows |
| Primary / secondary fire | RT or A / LT or B | Left / right mouse |
| Ascend / descend | RB / LB | Space / left Ctrl |
| Roll | D-pad left / right | Q / E |
| Boost | Left stick click | Left Shift |
| Drop mine | Right stick click | B |
| Cycle primary / secondary | X / Y | Page Down / Home |
| Pause | Start | Escape |
| Navigate, confirm, back | D-pad, A, B | Arrows, Enter, Escape |

**Stick settings** is in the pause menu and Setup Biker → Controls.
Each stick has a 50–200% sensitivity slider and separate X and Y inversion.
Back out to save with the pilot. Display output is fixed at 640×480.
Quit hands control back to Pinedra's launcher.

The generated missions use the presence of enemy files and alphabetical
order. Original progression, a complete playthrough, multiplayer, save
compatibility and full audio remain unverified. CD audio is omitted.

## Build and check

Use the repository's Linux build prerequisites including Docker. The default
review build compiles and links the game but packages only this README.
Collection CI publishes every *-mister folder. Keep the engine out of those
downloads until the upstream licence question is settled.

For a private local build, use a separate work directory and run

```sh
FORSAKEN_LOCAL_BUILD=1 ./build.sh "$PWD/work-local" forsaken
bash ports/forsaken/install_test.sh
bash ports/config/tests/titles.sh
bash ports/config/tests/run.sh
```

The build generates the Collection tables and builds both Collection and
`work-local/forsaken-mister/`. The latter is the engine directory for
`/media/fat/pinedra/forsaken/`. Use a matching runtime and Collection build.
Copying only the engine into a stock release cannot add a catalogue row.
The host installer test uses stand-in files. The ARM input test is
`work-local/forsaken-build/controls-test`. Run it in a scratch directory on
MiSTer with LD_LIBRARY_PATH set to /media/fat/pinedra/lib. Optionally set
PX_TEST_PILOT to a copy of a WASD pilot for save and reload checks.

## Credits and redistribution review

- [ForsakenX/forsaken at 5b248702](https://github.com/ForsakenX/forsaken/tree/5b248702ae922c29f11435a3747a2479539440d2)
  supplies ProjectX, scripts and the upstream notices. The local changes
  cover ARM alignment, SDL and GL setup, BMP loading, controls and menus.
- [ForsakenX/forsaken-libs at fa51e42e](https://github.com/ForsakenX/forsaken-libs/tree/fa51e42e1dad31f3745d787cb04338fbd32fa44e)
  supplies Lua 5.1.4, LuaSocket 2.0.2 and ENet 1.2.5 (statically linked)
  and OpenAL Soft 1.14 headers. OpenAL, SDL and GL use the Pinedra runtime.
  The local package preserves the engine and dependency notices, including
  Daniel Aquino and Pim Goossens' Lua binding notices and the script headers.
- The [upstream licence notice](https://github.com/ForsakenX/forsaken/blob/5b248702ae922c29f11435a3747a2479539440d2/LICENSE)
  and [licence FAQ](https://github.com/ForsakenX/forsaken/wiki/License-faq)
  distinguish community work from remaining original code. History for
  controls.c and title.c reaches the [initial import](https://github.com/ForsakenX/forsaken/commit/9fa7de8eabfacbe59565dbc0840c327123ce7dc5).
  GPL coverage of the entire engine has not been established. Review
  permission to redistribute before enabling public packaging.
