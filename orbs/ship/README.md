# ship

The files a finished program is handed over in. `orbit package` puts them together:

```sh
orbit package                      # the project here, for all that can be made here
orbit package boat.or              # one file, and dist/ ends up beside it
orbit package boat.or windows web  # only these
```

| for | what comes | made on |
|---|---|---|
| Windows | `dist/boat-1.0-win.zip` with one `.exe`; from a project on Windows a setup exe too | Windows, or anywhere with mingw-w64 and lld |
| the web | `dist/boat-web/index.html`, one page with all of it inside | anywhere |
| phones | the same page on a site: "Add to home screen" makes it an app, that also starts without a network | |
| Mac | `dist/boat/Boat.app` | a Mac |
| Linux | `dist/boat-1.0-linux.tar.gz` | Linux |

What it is called and what it looks like stands in `Orbit.toml`, and none of it has to:

```toml
title   = "The boat"
version = "1.0"
icon    = "icon.png"        # 256 x 256; an icon.png beside the program is found by itself
assets  = "levels music"    # files and folders that the game reads
```

- **Files are found by the same paths as before.** A packaged game goes to its own folder
  first. What is read with `embed` is in the program already.
- **An `index.html` beside the program** is its page, with its scripts taken in. Otherwise it
  gets a plain one.
- **When a packaged game stops by a mistake** on Windows, a box says why, and everything it
  printed is in `%LOCALAPPDATA%\boat\log.txt`.
- **Nothing is signed with a name.** Windows warns about a program from someone it does not
  know ("More info", "Run anyway"), and a Mac wants it opened from its settings the first
  time. Taking that away takes a certificate or a developer account.
- A page keeps all its files in memory, so a game with hundreds of megabytes of them is
  better off fetching them.

On Ubuntu: `apt install clang lld gcc-mingw-w64-x86-64`.

| | |
|---|---|
| zip | `zip_of` |
| Windows | `windows_resource` |
| Mac | `mac_icon` `mac_facts` |
| pages | `one_page` `page_facts` `quoted` |
| icons | `picture_size` `plain_icon` |
