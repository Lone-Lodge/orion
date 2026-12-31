# assets

Files a game needs, read in the background while it goes on.

```orion
edit files = new_assets()
want(edit files, "cave.pack")

# once a frame
loop path in arrivals(edit files):
    choose asset_or(files, path, "") as result Scene<Parts>:
        ok(cave) then ...
        error(why) then ...
```

- **Nothing waits for the disk.** Two threads read, in the order that was asked. In a page
  the files are fetched from where the page is.
- **The bytes are a text**, whatever they are: a picture, a sound, or data as text or
  packed, which `as result T` reads (`orbs/config`). `file_write("cave.pack", pack(cave))`
  makes a packed one.
- **Files that change:** `refresh` asks again for those that were written since. The old
  bytes stay until the new ones are here. A page does not notice.
- **When a file comes is up to the disk.** What has to be the same every time should wait
  until all it needs is here.

| | |
|---|---|
| ask | `new_assets` `want` `arrivals` `refresh` `forget` |
| look | `asset_or` `take_asset` `asset_is_waiting` `is_missing` |
| what the player brings | `folder_beside("mods")` `files_in(folder)`, without links and hidden files; `given_files()`, what was dropped on the page |
