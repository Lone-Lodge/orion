# ship

The files a finished program is handed over in. `orbit package` puts them together:

```sh
orbit package                      # the project here, for all that can be made here
orbit package boat.or              # one file, and dist/ ends up beside it
orbit package boat.or windows web  # only these
```

| for | what comes | made on |
|---|---|---|
| Windows | `dist/boat-1.0-win.zip` with one `.exe`; from a project `boat-1.0-setup.exe` too | Windows, or anywhere with mingw-w64 and lld |
| the web | `dist/boat-web/index.html`, one page with all of it inside | anywhere |
| Android | `dist/boat-1.0.apk`, only when `android` is said | anywhere with the NDK and openssl |
| phones | the same page on a site: "Add to home screen" makes it an app, that also starts without a network | |
| Mac | `dist/boat/Boat.app` | a Mac |
| Linux | `dist/boat-1.0-linux.tar.gz` | Linux |

The setup exe installs for the one who runs it, without admin, in a folder they choose, and shows up among the installed apps. Uninstalling takes
away the files it put there and nothing else, so a saved game or a folder that was there before stays. A launcher or a school runs it without its
window: `boat-1.0-setup.exe --silent --to=C:/Games/boat`, and `uninstall.exe --uninstall --silent`.

What it is called and what it looks like stands in the `Orbit.toml` of the project, or beside a
game of one file, and none of it has to:

```toml
title   = "The boat"
version = "1.0"
icon    = "icon.png"        # 256 x 256; an icon.png beside the program is found by itself
assets  = "levels music"    # files and folders that the game reads; the .glb in models and the .wav and .ogg in sounds go along by themselves
publisher = "Bo & Co"       # who made it, as Windows shows it
held    = "wide"            # or "tall", for a game that a phone does not turn
```

- **Files are found by the same paths as before.** A packaged game goes to its own folder
  first. What is read with `embed` is in the program already.
- **An `index.html` beside the program** is its page, with its scripts taken in. Otherwise it
  gets a plain one.
- **When a packaged game stops by a mistake** on Windows, a box says why, and everything it
  printed is in `%LOCALAPPDATA%\boat\log.txt`.
- **No files and lines of yours are in it.** Where it stops it says a number, `at #3f2a9c1b-12`, and `orbit way` with the report, the log
  or only that number says which file and line it was. What the numbers stand for is in `dist/kept`: keep it, and do not hand it out.
- **`licences.txt` goes along**, with the licences and thanks of Orion and of each orb the game is made of. `read_file("licences.txt")` has it, to
  show in the game. An orb with somebody else's work in it has a file named `LICENSE`, `NOTICE` or `.OFL.` in it or in its `assets`, and no more is needed.
- **Nothing is signed with a name.** Windows warns about a program from someone it does not
  know ("More info", "Run anyway"), and a Mac wants it opened from its settings the first
  time. Taking that away takes a certificate or a developer account.
- **An app for Android** runs on the phone's own processor with all its cores, and draws with Vulkan.
  It is for Android 10 and later and 64 bits. Google's tools are only needed to compile the C: set
  `ANDROID_NDK_HOME` to [the NDK](https://developer.android.com/ndk/downloads), or have Android Studio put it where it does.
- **Its key.** Android takes a new version only from who made the old one. The key is made the first
  time, in `~/.orion/android` or where `ORION_ANDROID_KEY` says. Keep it, and keep it to yourself. The
  versions must grow: `1.2.3` counts as 1002003.
- **On the phone** what it prints is in `adb logcat -s orion`, and a box says why it stopped. Back is the key
  escape. A keyboard on the screen and the clipboard are not there yet. `env("LANG")` is the phone's language.
- A page keeps all its files in memory, so a game with hundreds of megabytes of them is
  better off fetching them.

On Ubuntu: `apt install clang lld gcc-mingw-w64-x86-64`.

| | |
|---|---|
| zip | `zip_of` `names_in_zip` `read_zip`, which refuses one that is broken, too large or leads out of its folder; `leads_out(path)` |
| Windows | `windows_resource` `windows_facts` |
| Mac | `mac_icon` `mac_facts` |
| Android | `android_facts` `android_icons` `apk_of` `apk_to_sign` `apk_signed` |
| pages | `one_page` `page_facts` `quoted` |
| icons | `picture_size` `plain_icon` |
