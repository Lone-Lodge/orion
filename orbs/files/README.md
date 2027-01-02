# files

Files, folders and other programs.

```orion
loop name in list_dir("src"): print_line(name)
write_file("notes.txt", "done")
made = capture_stdout("git", ["rev-parse", "HEAD"])
```

| | |
|---|---|
| [`os`](docs/os.md) | files and folders, paths, and programs that are started |
| [`file`](docs/file.md) | a large file a piece at a time |
| [`watch`](docs/watch.md) | which file has changed |
| [`known`](docs/known.md) | only what the other one does not have |
| [`compress`](docs/compress.md) | small and quick, for what one reads oneself |
| [`zip`](docs/zip.md) | several files as one, which everything opens |
| [`deflate`](docs/zip.md) | bytes made smaller as zip and png do it |
