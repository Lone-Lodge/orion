# A windowless errand

Build with `bash tools/bootstrap.sh --no-tests` at the repository root.
Run these commands there in order. The save directory is for tests only.

```bash
export ORION_SAVES="$PWD/tests/game_parts/build/saves"
python3 tests/game_parts/check_readmes.py
cd tests/game_parts
../../dist/orbit.exe test
../../dist/orbit.exe run src/main.or
```

The Python check runs the first complete Orion program from each README,
then reads the four sample rule files. Orbit test runs the seven orb suites.
The last command runs the errand. Exit zero means the checks passed.

Rut offers a quest. The player selects an Arabic answer using the keyboard,
then fires the find ability with a reassigned key. Its news puts oil in the
bag. The quest finishes once. The test saves to disk, loads into a fresh
player and compares the serialized state byte for byte. It checks the
conversation, cooldown, oil and completion count again after loading.
The language tag and key map are saved. The menu, translations and rule
books are inputs and can be rebuilt. No window is opened.

## Notes from trying the READMEs first

- Searching for bag and talk found the widgets that show them. The rules
  live in `inventory` and `dialogue`. The chosen keys live in `steer`.
  Searching for keys alone found dictionary keys.
- Inventory said nothing was half done. I expected three oil to stay out of
  a single slot holding two. Two went in and the call returned one. The
  recipe and beach also mentioned goods the example had never declared.
- Quest, dialogue and ability showed existing game state. I tried empty
  constructors successfully, then tried passing each book to the constructor.
  All three take no arguments. Pass books to the operations instead.
- The quest example suggested either feeding or chasing wolves would
  unlock the light. Feeding left the light locked. I also expected a
  previously opened goal to wait again after losing the required oil.
- The dialogue fragment reused `news` and hid the page and answer order.
  Keep each result and use the full answer name after the last page.
- The ability example used speed without declaring it and showed only
  the target joining. Both actors must take part.
- The key assignment prose looked like a statement. Ignoring the returned
  name failed compilation. I also expected a swap to preserve the other
  action even if the first action had only a pad button.
- The UI example took an existing screen. I tried `Screen()`, then Enter
  alone. A screen is a record, and the first Enter with no focus only
  selects a button. Down followed by Enter activates it.
- I simplified the language example to two names. I expected translated
  words and got 0 and 1. The concrete enum has names, but its generic
  shape here is i64. Use named lookups for such menus. Preserving enum
  metadata in generic calls would allow typed lookup without this limit.
- In the combined program I declared only file access for main. Printing a
  load error also needs console access. Letting Orion infer it worked.
