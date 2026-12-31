# Changelog

Notable changes to Orion. Format follows [Keep a Changelog](https://keepachangelog.com/),
versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- **Trees of what one can learn** - the orb `talents`: experience, levels and points out of a `.talents` file, drawn as a tree, and what each talent does with the numbers
  of the game. In Darkwood one has a bag (I), what the warden has learnt (K) and a journal (J), and a first quest: Runa by the stairs in the town has lost her son.
- **Something to gain in Darkwood** - the fallen are searched, herbs are picked, and what one finds is eaten, drunk, rubbed on the blade, made into something better or sold to a
  trader. Three contracts hang on a board in the square, and what one told Runa leads to one of two more quests. What one gets is told at the edge as it comes, and the game is kept.
- **Splashes in every game** - who walks, runs or falls into water with `use adventure` throws it up and is heard, with no line of its own.
- **One ring for everything in the editor** - Space over a thing has what is done with it, and over the ground all there is to take. Write while it is open, and it is a search in its middle: Space, "wall", Enter, and the
  wall is in the hand. F2, Ctrl F and Ctrl K open it too. W, E, R and Q choose between move, turn, size and all of them, Ctrl P plays and pauses, and the right button with W A S D flies. Only the scene, the values and the library stand there at first;
  what is in the hand brings its own tool. `toolbelt` has the search for every game.
- **A calmer editor** - a press on a thing only chooses it, and the ring comes with Space or the right button. The values lie over the picture while something is chosen, on the side where it is not and no taller than
  they need, so the picture never jumps. The header has one button for the tools in place of five, Esc no longer shuts the editor, a copy stands beside what it was made from, and what a pen has drawn is chosen. Stop shows the whole world as it began, where it left an empty one.
- **What one walks on remembers it** - the orb `tracks`: grass lies down where somebody goes and rises again, snow and sand keep the print of each foot
  until snow falls or a wave takes it, bushes and flowers give way and swing back, and trees are firm. It costs the card nothing before anybody has trodden.
  `scenery`, `turf`, `flora`, `woodland` and `adventure` know it, and in Bramblewick one leaves tracks on foot (P).
- **Blows and bites are seen** - `move = "strike"` on an ability in the `.rules` has the one who uses it do that movement out of the folder `moves`, and with a `cast_time`
  it hurts when the blow lands. People with `character` do what `moves` and `PlayMove` say, over how they walk.
  `move("flinch")` in a rule has the one who is hit do something too.
- **Darkwood** - `games/darkwood` is a world to try the engine on, with as much in the picture as the large games of today: an old wood, deer and wolves, a battle of
  325 figures and a town in two levels with its fair in low winter sun: a stage, stalls full of goods, shingle roofs with snow and icicles. One rides there as one wants, or sees it as a film of 80 seconds that is the same every time, so that versions can be measured against each other.
  The kits `wildwood`, `horde` and `wildlife` make it, on `oldwood`, `vale`, `fair`, `villagers`, `stallion` and `saddled`. `own_picture` in a game without a `main` draws a world
  of its own in place of the scene.
- **A large game starts sooner the first time** - a look is made for the sort of picture it says it is drawn on (`onto`), and the rest when the game has begun. Darkwood made 316
  shaders before it was there and drew with 99 of them.
- **What is far off costs less** - `place_model` in `patchwork` is for a town one walks in: each part of it gets simpler by itself as it is farther off, with no corner finer than a pixel
  and nothing that stands inside or behind (`in_dots` and `only_seen` in `detail`).
  Figures of `extras` and `flesh` throw simpler shadows in the wide rings, where a pixel is larger than the difference, and their own close by.
- **Barrels, crates and baskets are pushed** - the orb `jostle`: what stands loose in a large place is reckoned with only where somebody is, and is pushed by who plays, a horse and the people
  there. Darkwood's town has 65 of them.
- **Wolves go round one** - in Darkwood the pack comes back from its hunt and circles who rides or walks slowly, nine metres off, stops now and then and gives way when one rides at it.
- **People who do things with each other** - the orb `company`: they haggle over a table and hand over the fish and the coin, have it weighed, talk in rings of up to five, sit
  and drink together, and listen and clap to who plays. Who does what in which order is lines of text (`market.company`), and what each trade does by the hour is another
  (`town.trades`): a seller calls somebody over, and at night they go home and in by the door. They turn their heads to whom they talk with, their hands reach
  what they take (`Heed` in `extras`), they look at and greet who comes by, stop at a drawn sword, and seek a roof when it rains. In the towns of `fair` and in Darkwood.
- **What one walks straight through is told** - a thing with `form` or `model` larger than half a metre that says nothing of `solid` is named once in the console, in a game with `walks = true`.
  `solid = false` says that it is meant.
- **Darkwood is heard** - wind and birds in the wood, the fountain and the fires in the town, and steps and hooves after what is trodden on: stone, earth, leaves or grass.
  `hoof_on` in `thuds`; a game with `own_picture` is heard from where its own picture is seen.
- **Every place in Darkwood has a sound of its own** - firs that sough, open wind, crows over the snow and a market full of voices go softly over into each other. The horse breathes and its harness creaks,
  wolves howl and owls answer far off, the battle is heard blow by blow and as a roar, and music of its own follows calm, danger, fight and town.
  `wild_call` (thirteen sounds of animals and trees, twelve of them recorded), `wild_firs` and `wild_crowd` in `wilds`, `fight_heard` and `din_of` in `horde`, and `wide` in `playing`.
- **Water answers who is in it** - each step, stroke, jump and rise throws up drops, is heard and leaves rings, and who swims or wades has a wake behind it.
  `splashes_heard` in `adventure`, `Rings` in `sea`, `splash` in `vfx` and `splash_on` in `thuds`; in Bramblewick one meets it on foot (P). It costs the card nothing where nobody is.
- **Several movements at once** - `moves = "dance + wave on left arm at 0.5"` lays them on each other, for all of the body or a part of it, each as much as one says, and one goes softly
  over into the next. The window Animate has a row for each. Models from Blender do it too, with `on bone Tail`.
- **Curves for movements made by hand** - Curves in the window Animate shows how a hand, a foot or the head goes from star to star: pull a star up, down or along, pull how steep it is
  there (Ctrl for one side), or say straight or still. The figure follows at once. `ui` has `trace`, a line through many places.
- **Finer grass** - `turf` has twice as many blades close by, each a thin arc, combed in tufts with a few dry ones, and as few further off as before.
- **Effects of 2026** - smoke is clouds with shadow in their folds, worked out once on the card and lit from six sides. Flames stand, are drawn out and let go, and are no longer
  burnt out to white. New looks in an `.effects` text: `haze` (hot air), `ripple` (a blast that bends what is seen through it) `drop` (water with the sky in it) and `stain` (soot on
  the ground), with `bends`. Smoke shades the ground, and a lamp may fly with a part (`go`, `along`, `falls`). `burst` has a flash, a wave, glowing soot, a skirt of dust and clods that trail smoke, `splash` a crown and a pillar, and `torch`, `embers`, `magic`, `muzzle` and `firework` are there from the start.
- **Fire, smoke and surfaces from the ring** - press a thing in the editor while the game runs, and point: the ball is gold, the fire is violet, and a
  press writes it in the scene. `effect = (name: "fire", high: 1.4, tint: (0.1, 0.35, 1))` puts any effect of `vfx` in a scene (`use effects`), its height, glow, colour and
  each part of it changed while it burns. A window beside the ring shows the surface on a ball and the effect burning by itself. A brush lays one surface on many things, and "Keep" writes one's own fire or surface as a template. The castle's walls, roofs and banners each have a ring of surfaces, and wear what one points at before it is pressed.
  In Bramblewick the walls, roofs and banners of the castle take gold, polished stone or light as well.
- **Models and sounds as others hand them out** - put a `.gltf` with its files, an `.obj`, an `.fbx`, a `.blend`, a `.stl` or a `.ply` in `models`, or an `.mp3`, `.flac` or `.m4a` in
  `sounds`, also while the game runs, and it is a `.glb` or an `.ogg` beside it at once, and anew when it is saved anew. The first two take nothing else, the rest Blender on the computer. A `.glb` whose pictures lie outside
  gets them inside. What somebody saved there is never written over. The orb `convert`.
- **The next start after a change is at once too** - `orbit run` begins with the last version that ran, and when only a scene or a `.ui` was changed with the one before, while the
  new one is built: 0.1 s, before 20 to 28 s for the 3D template.
- **Tools in windows of their own** - pull a tab out of the editor and put it on another screen, with other tabs in it if you like. On Windows and Linux.
  `window_beside` in `window`, `show_beside_window` in `gpu` and `draw_ui_beside` in `ui` do the same for any program.
- **Four views and layouts in the editor** - see the scene from above, from the front and from the side beside the game, and choose and pull things in any of them. Set the desk
  as you like and keep it under a name, for every game. A view that is away costs nothing. `show_beside` in `render`.
- **An error says where the wrong value came from** - "argument 1 to `total` is a `[text]` but the parameter is declared `[number]`; `b` is given on line 9, from `names` on line 2". One mistake is told once, and not again of all that is read from it.
- **The 3D template starts each time again** - now and then it stopped before the first picture, for something a picture that is only gone through had given back.
- **A packaged game does not say what files it is made of** - where it would say `foes.or:137` it says `#3f2a9c1b-12`, and `orbit way` tells its maker which line that is.
  `licences.txt` goes along with every game, with the thanks that the fonts, faces and recordings in it ask for. `orbit get` says when an orb is somebody else's code.
- **`orbit package` again with nothing changed is at once** - before 40 s for the 3D template on three systems.
- **An orb from somebody else reaches only what you allow** - `orbit add` asks before it takes one in: files, the net, other programs, the rest of the computer, or
  C code that nobody can check. The answer stands under `[allow]` in Orbit.toml. The compiler follows everything the orb calls and makes no program when it reaches more, and
  `orbit update` asks again when a new version wants more. Before, an orb had all that the program has.
- **A function says which errors it can give** - `-> result number or BuyError`, where `BuyError` is a type of one's own. A `choose` must have an arm for each, and the build names the
  one that is missing. `?` hands on an error of the same type, puts it in the case that is there for it in another, and makes it a text for a plain `result T`.
- **Types with a condition** - `type Month = 1 to 12`, `type Share = 0.0 to 1.0`, `type Name = text where length(value) > 0`. A value that is not one is stopped when the program is
  built wherever that can be told, `after(13)`, and else where it is given, with the value and the place. `x as maybe Month` asks, `text as result Hero` answers with an error that
  names the field, and `proven` counts on it.
- **Values in the editor stand in groups** - Place, Light, Surface and the others fold, names and fields stand in line, a turn is in degrees and a model is chosen by its picture.
  The chain changes all sides of a size together, the bent arrow has a value as it is by itself, and Add lists what the thing does not have yet. `orbs/inspect/values.told` says what each is called.
- **Cost says whether the game holds 60 and 120** - and what the card does is told in groups with a sum, as Light and Shadows, that open to show each shader.
- **A `use` that is written goes first** - `is_ok` in a game that says `use option` no longer makes `unwrap_or` a word of two orbs.
- **Quests and talks are tried in every order before anybody plays** - `orbit test` in a game with `.quests` files tells of a quest that can never be begun or done, or can be begun so
  that it never ends, step by step: whom one talked with, what one answered, what is left to do. It also names each line in the `.talks` that can never be said. Nobody writes a test for it.
  All of Darkwood takes 1.5 s. It stands on `check_every_state` in `tester`, which tries every move from every state on all cores; `stuck_quests` is for a game that has only a few of something.
- **A new game is there at once** - what `orbit new` makes is the template under another name until something is changed in it, so it starts as the program
  that the template was built to before: 0.1 s to its window, before 28 s. Its own code is built meanwhile, and a first change is seen as fast as any. The launcher of an
  installed Orion builds the templates while one looks around.
- **`orbit check` says what is wrong in seconds** - it makes no program any longer, so a whole game takes 25 s and not 83, and the compiler stays for five minutes: after a
  change the answer is there in 1 to 3 s, also while something is still wrong. `--whole` goes through all of the orbs as well. A change in a game's main file is seen as fast as one in any other under `orbit run`, and
  one mistake is no longer told of as several.
- **What moves goes evenly on fast screens** - the time that a program is told was in whole milliseconds, so on a screen with 165 pictures a second a step was 6 or 7 ms for 6.06.
  Now it is exact, and evened out by how the screen shows its pictures. Turns that come as they can are told as they are.
- **An installer that takes away only its own** - the setup exe of a game keeps a list of what it laid there, and uninstalling removes that and nothing else;
  before, it removed the whole folder, whatever folder one had chosen. It has the game's icon and name, speaks English or Swedish, can be made on Linux
  too, and runs without its window with `--silent --to=C:/Games/boat`.
- **Sounds and pictures change while the game runs** - a `.wav`, `.ogg`, `.png`, `.jpg` or `.ttf` that is saved in the project is heard and seen at once under `orbit run`.
- **The editor in 2D games** - F1 in a game in the plane takes hold of what stands in the picture: press it, pull it, turn it, size it, copy it and take it back, with the same
  ring as in 3D. The 2D template puts out trees, arches and stones from the ring on Space, and they are seen in the game before they are let go. What
  lies far behind stays under the hand though it goes by slower.
- **Light by hand in 2D** - `light`, `casts` and `air` on things in a scene in the plane: lamps that need no picture, shadows of what is there or of a shade nobody sees, and the time of
  the day. *Light* and *Hour* in the editor's rings put them there, and the 2D template goes from day to night at a press.
- **Ground painted with a brush** - *Ground* in the ring on Space paints moss, bare stone or air in the 2D template while it runs, tile by tile or a box at a time, and the map grows
  when one paints outside it. The orb `tile_brush`, for any game that reads its ground as `rows`.
- **Things in the plane that go by themselves** - *Draw its way* in the ring round a thing, also in 3D: draw the curve in the picture, and it goes along it, faster or slower as its
  stops stand on the line of time. *Stand on it* makes a part a lift that takes the runner along (`goes` in `flat`, `solid` in `tiles`).
- **A tuple in a case** - `if let some((x, rest)) = pop(s):`, also in `choose` and `loop let`, with values in it: `step((0, y)) then`. `if let` and `loop let` take every
  pattern that `choose` does: `if let some(3 to 5) = n:`.
- A function that takes an `edit` is a value like any other: `systems: [function(edit World)]`, `loop system in systems: system(edit w)`,
  `run(edit w, move)`, and one written where it stands, `(edit w: World): w.n += 1`. What it is given is not copied. A list or a
  tuple may be the type of what a lambda takes, `(xs: [number]): length(xs)`.
- A `require` that falls says what it compared, `left:  [3, 3]` and `right: [6]`, and `orbit test` asks every `example` in your files.
  `orbit test games/pong/pong.or` tests that file, and no longer all orbs of the folder one stands in.
- Two names for one list or table are the same without a look at what is in it.
- A value in a text is shaped where it stands: `"{x:.2}"` two decimals, `"{name:10}{n:>8.1}"` columns, `"{h:02}:{m:02}"` a clock.
  `with_decimals` works in a web page, which it did not, and writes large numbers whole.
- A list is taken apart in a `choose`: `[] then`, `["go", way] then`, `[first, ..rest] then`, and in `if let` and `loop let`. A place
  may be a pattern of its own, `[((x, y), steps), ..rest] then`.
- `split(word, "")` gives the letters.
- A function of one's own may be called `push`, `get` or `contains` although the language has one: in that file, and in the
  project's files that use it, a call is a call to it.
- `is_open(handle)` in `file` and `net` was called `ok`, which took the word from every `result` in a program with `use file`.
- `other then f(other)`, last in a `choose` on a type with cases, names all that no arm before it took.
- `loop 3:` and `loop 3 times:` are refused with the right words.
- `lookup(t, key)` gives a `maybe`: `lookup(prices, "tea") or 0`, `if let some(p) = lookup(prices, "tea"):`.
- `combine(words, {}, (t: table of number, w): ..)` takes the table's type from the function.
- A type of one's own may be called `Option` or `Result`; `maybe` and `result` go on as before.
- The arms of a `choose` may stand on one line, `choose way: up then down, down then up`.
- A function written for any type is handed on by its name, `each(rows, max_of)`; `each(rows, (r): r[0])` where `rows` holds fractions, and
  `combine(words, [], (t, w): append(t, w))` without a written type.
- `combine(names, Leaf, put)` where `Leaf` is a case of a type of your own learns what the tree holds; the names came out as numbers.
- `sum(each(cards, (c): c.value))` was 1.5e-323 where another sum in the program had fractions; it is 3.
- `xs[i mod 2] = v` wrote to `xs[i]`; what stands after the place is an error, and `mod` and `div` are answered with `%` and `//`.
- `day = if known then day else return error("no")`, with `break` and `continue` too, and the same in a `choose` that gives a value.
- `combine(xs, (99, -99), ((lo, hi), x): ..)` where the answer gets fractions.
- `[a, b] = split(..)` and `if some(x) = ..` are answered with how it is written.
- A whole game compiles in about seven eighths of the time (Vårdeld 27.8 s, now 23.8): the search for the numbers with fractions goes one round less over every function.
- `if let some(x) = word then length(x) else 0` gives a value. A pair with a fraction comes out of a `maybe (text, number)`.
- One new line in a game no longer compiles the whole engine again: what the compiler makes by itself is named by where it stands and not in turn, so the finished parts of `ui`, `editor` and the rest are used as they are. Vårdeld: 34 s, was 61.
- A function written for several types is kept once where the copies are the same instructions: a large game is a tenth to a fourth less program.
- `f(x, y: k)` finds `k` also in `loop parallel` and in a function written on the spot.
- `define main(words: list of text)` is given the words the program was started with. It built and crashed.
- `find_where(users, (u): u.id is 3) or error("no such user")` makes a `result` of a `maybe`.
- `?` where the function cannot answer with the failure is an error; it gave a random number, or a crash. In a function with `edit` it hands
  on the error of a `result` of another type.
- `find_where(users, (u): u.id is 3)` gives a `maybe`.
- `max(xs)` and `sort_by(xs, (x): x.age)` are refused with the right word, `max_of` and `sort_by_key`.
- `edit best = {}` holds what is put in it, as `edit xs = []` does. `get_or`, `map_values` and `loop k, v` on such a table answered with
  the bits of a fraction; so did `map_values` on every table of fractions.
- `sort_by_key(pairs(prices), ((_name, k)): -k)` works for fractions, and so does `choose (a, b)` with `(some(x), some(y)) then`.
- A type of your own keeps functions, pairs and tables of the type it is given: `Bus<Score>{listeners: []}`, `Cache<number>{seen: {}}`.
- `iter` has `pairs(t)`, a table as a list to sort or count, `zip(a, b)` and `group_by(xs, key)`. What `map_values(t)` holds is known to
  a function handed on with it, `each(map_values(shop.items), (i): i.price)`.
- `(x): print_line("{x}")` may be handed to `f: function(number)`, which wants no answer; it was refused. `length`, `print_line`, `to_text` and
  their like are handed on as any function, `each(words, length)`.
- What is wrong with the question of an `if` is told once, and what stands under it is still its block.
- `(w: W): w.n` handed to what wants a text stopped the program when it ran; now the compiler refuses it. A loop's name that is called
  no longer brings an orb with a function of that name.
- Tuples stand in order, `(1, "a") < (1, "b")`, so one is a key to sort by: `sort_by_key(players, (p): (0 - p.score, p.name))`.
- `"12" as maybe number`: some number, or none when the text is no number. `sort_by_key(players, (p): p.name)` in `iter`, and `letter_code("a")` and `letter_from(97)` in `text`.
- **`ages["Bo"] or 0`** - what is missing in a table or a list is what stands after `or`, worked out only when it is needed: `seen[word] = (seen[word] or 0) + 1`.
  Several in a row are asked in turn. It stopped the program before.
- **Pictures that bend in 2D** - `bends` on a thing: cloth that hangs, a flag that waves, a tree that sways from its foot, and with `hangs` a scarf that goes with the neck of
  the one who runs. *Bend* and *Cloth* in the rings. The orb `swing` is how they swing, and `bent_along` in `flat` draws any picture along a line.
- **Fire, smoke, rain and snow in 2D** - `effect = (name: "fire")` in the scene, or *Effects* in the rings, with eleven ready ones, and one's own as data. What glows lights what is round
  it, and `PlayEffect` plays one once. The orb `particles`. *Physics shapes* in the ring draws what the game really meets with over the picture.
- **Graphics settings as other games have them** - Low, Medium, High and Epic, and each part by itself: anti-aliasing (off, FXAA, MSAA 4x, TAA), texture filtering, textures,
  the sharpness of shadows and reflections, lamps with shadows, detail far off, grass and effects. A game has its own row with one line, `quality("crowd", low: 0.3, medium: 0.6, epic: 1.5)`,
  that says what each level gives. In `game.config` the levels are now called `low`, `medium`, `high` and `epic`, before `simple`, `middle` and `full`.
- **Aseprite files and sprite sheets** - `pictures()` in a 2D game names `.aseprite` files, sheets in rows and sheets with a .json from Aseprite or TexturePacker. Tags are
  moves, each picture is seen for as long as the file says, and *Pictures* and *Plays* in the rings put them out and change what they do. The orb `aseprite`.
- **Figures in the plane are posed by hand** - *Pose* in the ring round the figure of the 2D template holds time: pull a hand and the arm follows, pull a foot and the knee bends, and
  there is a key in the move, on a line of time. Moves are mixed, so that who runs waves meanwhile. The orb `poser`, for any figure of `cutout`.
- **Every game keeps a report when it stops by a mistake** - a game made with `engine` writes why, and the way there, beside the player's saved games. The next start says once
  that it stopped and where the file is. Nothing is sent anywhere, and nothing of the game or what was typed is in it. `orbit way` reads it with file and line.
- **Bramblewick is heard** - a lake laps, a river runs, the wind goes through each wood, birds sing there by day, each from its own tree, and crickets play on summer evenings, and it rings among the houses. It comes by itself of
  what is drawn. What is mixed or drawn for the ear in the editor is kept with the castle.
- **The foot of a menu tells its keys** - which key or button chooses, goes back and changes category, drawn as it looks on the keyboard or the pad that is in use, in the menus and
  settings of every game. `key_hints` in `ui` has it for a game's own menus.
- **Nature as it was recorded** - the orb `wilds` has wind, rain, a brook, a shore, a fire, drips, crickets, birds and thunder (CC0), as beds for the sound places of a scene. A program
  holds only those it asks for.
- **A public name means one thing** - 118 names that two or more orbs shared have names of their own, as `CrowdPlace` in `throng` and `LandPlace` in `terrain`, so that a program that uses both need not say
  which, and none stops building because an orb took a name. `shared_names_test` refuses new ones. 45 are left, to go when their orbs are joined.
- **Fewer orbs, each a whole** - small orbs that one wants together are being joined, with their old names as parts of the new one. First `models`: `glb`, `convert` and `bvh`, so `use models` in their place. `images`: `png`, `jpg`, `svg`, `aseprite`, `texels` and `qr`. `water`: `water` and `sea`. `weather`: `weather`, `outdoors`, `seasons`, `climate`, `scenery` and `skydial`. `foliage`: `turf`, `flora`, `garden`, `woodland`, `vine`, `thrive` and `tracks`. `cloth`: `cloth` and `soft`. `motion`: `motion`, `mimic`, `movebook`, `puppet` and `posture`. `camera`: `camera`, `photo`, `film` and `travel`.
- **An orb is its folder** - every `.or` file in it is a part of the orb, whatever it is called, and they see each other as one file would. Only `Orb.toml` has a name of its own.
  A file that begins `with engine` is what a game that uses the orb is given besides, and `with no main` how a program begins that does not say it: before, they had to be called `systems.or` and `start.or`.
- **Every orb says what it is in one form** - an `Orb.toml` holds its name, version and one line of what it is, also for the 15 that had none. The list of what an orb uses is gone from there:
  it stands in the `use` lines, and the list by hand was wrong in 19 of 90. A gate, `orb_form_test`, keeps it so.
- **Who walks is heard** - in time with the feet and by what is underfoot, in 3D (`adventure`, with `underfoot` in the scene) and in the plane (`arches`). The orb `thuds` has 103 recorded steps and blows.
- **A thousand sounds at once** - the 64 loudest where one stands are made, and the rest wait at next to no cost. Before, what was started after the 64th was never heard, however near it was.
- **Sound is made on another core** - the game says what is to be heard, and a helper makes it (`speak`), sample for sample as before. In Bramblewick the game's own core has less to do than
  before there was any music in it. `aside_in_order` in `aside` is the helper that remembers from one job to the next.
- **How loud a game is** - `loudness_of` in `sound` says it in LUFS, as television and consoles reckon it.
- **The 3D and 2D templates have music and sounds** - `sounds.or` and `sounds/course.tune` in each.
- **Real instruments** - the orb `orchestra` has a violin, strings, a cello, a harp, a flute, a horn, a piano and timpani, recorded note by note (VSCO 2 Community Edition, CC0). `keys(violin, 0.35)` in
  a tune plays the notes of its part on one, and any .ogg with a comment `KEYS` is an instrument too.
- **Places that sound** - Sound places in the editor: pull a box over the ground, and choose what is heard in there (wind, rain, drips, a brook, a shore, fire, crickets, birds, a hum, or a
  sound of the game's own), how long it rings and which mood of the mixer there is. It is `sound_zone` in the scene, and needs no code.
- **Above and behind in headphones** - the row Headphones in the settings of every game, `set_headphones` in `sound`: what has a place is heard from in front, behind, above and below. The measurements are of KEMAR, by Bill
  Gardner and Keith Martin at the MIT Media Lab.
- **A mixer for the sound** - a thing in the scene with `mix` says how loud a group of sounds is and what it goes through: filters, a compressor, an echo and a
  reverb of its own. `mix_mood` makes one that is there for a while, as combat, the menu or under water, and one glides into the other. The tool Mixer in the
  editor has a line and a meter for each group. `PlaySound` and `playing` take a `group`.
- **Two who build the same scene** - git joins `.scene` and `.ui` files thing by thing in a project that `orbit new` made: one moves a house, another paints it,
  both put in new ones, and all of it is there. Only what both gave another value is left to choose. It is the orb `merge`.
- **A project says which Orion it is for** - `orion = "..."` in `Orbit.toml`, and another one says so when it builds it. `orbit version` tells which this is.
- **A runner that can more** - `can = ["double jump", "wall", "dash", "slide", "ledge"]` in the scene: a somersault in the air, down along a wall and off it, a dash, a
  slide in under what is low, and a hand on an edge and up (`move_about` in `tiles`). The Orion figure in the plane has a move for each, and the 2D template a place.
- **Walk in what you build, and say what happens there** - in Bramblewick P goes into the castle on foot from where the hand is, and back. The ring round a gatehouse, a house or a chest
  locks it, puts something in it, or makes a place one to reach, and it is played at once: a locked gate has its iron down until somebody has the key.
  A person is put out with a press, or goes round by a way that is drawn, and wants something, thanks for it and has something to say.
  Or they keep guard: they see, doubt, call out, give chase and remember, V on foot shows what each of them sees and knows, and R has one do it another way in the middle of it.
- **Showcase is a house one walks through** - doors that slide open, steps that sound of what the floor is, a sound for each room, a pool where the water is worked out and
  runs over from the falls, a sky with clouds over the glass, lawns in the greenhouse and a land that is cut through so one sees its earth.
- **The 3D template can be begun again** - at the ring, with all of the stars back.
- **Rules said on the thing itself** - the orb `story`: a door that opens with a key, a chest with something in it, a place to reach, somebody with an
  errand and lines of their own, as words in the scene and with no code. It tells at once what cannot be meant, also a game that cannot be
  finished because the key lies behind its own door.
- **Rules, minds, bags, quests and talks with a line of `use`** - `use ability`, `mind`, `path`, `inventory`, `quest` and `dialogue` in a game of components: `states = ["wolf"]`, `mind = "wolf"`, `walk_speed`,
  `carries`, `pickup`, `holds_goods` and `talks` in the scene, and `.rules`, `.minds`, `.goods`, `.quests` and `.talks` beside the program, in space and in the plane. They know of each other by the facts of the game (`Note`, `fact`), and
  are read again when they are saved while the game runs. F3 under `orbit run` shows what a figure is, wants and has just been through, and F4 the next.
  The ring of the editor has them too: a mind, a state, a team, goods or a talk for the thing that is chosen, while the game runs.
- **People who walk** - `use character` and `character = 1.75` on a thing in the scene is somebody on two legs who goes where the thing goes, led by a mind, a path or the game, with
  steps, lean and turns from how fast it moves and feet that do not slide. With `ragdoll = 8` its body falls when the thing is destroyed, as it went, and lies there eight seconds.
- **A list of names beside the whole orb** - `use option (is_some)` and `use option` in one file show all of `option`; before, the list hid the rest, so what one feature of a
  game asked for by name could stop another from building.
- **What a game's own component is changed to in the editor or the scene holds at once** - it was kept from before until the game began anew.
- **Abilities can more** - `cast_time`, `charges` and `look` of an ability, what is cast can be broken off, and the rules can `spawn`, `destroy` and `note`. A `lower` in a want goes by where a number began when it has no `most`.
- **Hundreds who think cost less** - in a throng a mind looks at the eight nearest and at the others by turns: 300 who see, choose and walk among 600 take 2.5 ms a step in the cloud, a third less than before.
- **All of a component in a system** - `places: column(at)` and `who: World`, for an orb that steps all things in one go.
- **Text that knows its keys** - `says = "Press [jump] to leap"` in a `ui/*.ui` draws the key that jumps now: a key of the keyboard, a button of the mouse
  or the pad, whichever is in use, and the one that was chosen in the menu. `[go]` is all four ways, and `action = "jump"` has a button pressed with it.
- **JSON straight into your own types** - `file_read("save.json") as result Save` reads JSON and says line and column of what is wrong, and `write_json(value)`
  writes any value: `none` is `null`, the choice `red` is `"red"`, `ball(3)` is `{"ball": 3}`.
- **`or` for what may be missing** - `find(name) or "nobody"` gives what a `maybe` or a `result` holds, or what stands after `or`, and that is worked out
  only when it is needed. Several in a row are asked one after another: `mine(x) or yours(x) or 0`.
- **Patterns that find, change and split** - `regex` has `regex_find` and `regex_all` with the parts of what was found, `regex_replace` (`"$2: $1"`),
  `regex_replace_by`, `regex_split`, `\b`, `{2,4}` and as few as possible. It counts letters, not bytes, and no pattern can make it stand still.
- **Functions put together** - `compose(shout, count)` works for functions of any types: what a handed function takes tells the types. A pair out of a loop is known
  too, so `sort_by(pairs, ((a, n), (b, m)): n > m)` needs no types. What a case holds may have a name, `box(wide: f32, high: f32)`, and `"12a" as number` stops with its line.
- **Signs over things in the world** - `over = it.at` in a `ui/*.ui` hangs a part over a thing, in 3D and in the plane, and `stays = true` keeps it at the
  edge of the picture while the thing is outside it.
- **Words as large on every screen** - on a screen larger than 1600x900 menus, words and the loading screen grow with it; at 4K they were less than half the size.
- **Menus are heard** - a tick where one points, a click for a press, a step for each notch of a slider, two tones for a switch (the orb `buttons`), turned
  up and down as a group of its own. "Read the menus aloud" has our own voice say what one comes to, in Swedish or English.
- **Quit** stands in the menu of every game on a computer. What is played is kept first.
- **A page begins sooner** - almost all of the wait before the first picture was the browser making large shaders ready. `shader` writes them in half
  as many words, with small functions laid in where they are called, which Chrome on Windows makes ready up to four times as fast. The same pixels are
  made ready once for all looks that have them, and what `render` needs for light that bounces and for
  mist, `ui` for its text and `loading` for its mark is asked for from the start (`ui_look`, `loading_look`). A page begins with
  the looks that do only what is seen, and a whole one is made when somebody asks for it (`look(.., held: true)`).
- **Which picture stood still, and why** - `orbit run --record` says how even the pictures were and what took the time in the worst of them, with file and line. It looks at
  the program a thousand times a second, so the functions that take the time are told with nothing written in the code, and what it waits for. It says which lines hold the memory, what only grows, and what is taken and left in each picture. `orbit compare` holds
  the last two runs beside each other and says only what changed. A `measure` that lay last in another made all that came after count as a part of it, and no longer does.
- **A stop says the whole way there** - when a program stops by a mistake or reaches for memory that is not its own, `orbit run` says each function it came
  through and on what line. A game that was handed out writes only addresses in its log and its fault report, and `orbit way last.save` turns them into functions and lines
  with what `orbit package` kept in `dist/kept`. What is handed out no longer has the folders of its maker in it.
- **A real debugger** - `orbit debug game.or` stops at a line, steps, and shows every name with what it is, as Orion writes it: `Wolf{name: "grey", hp: 5}`,
  lists, tables, `maybe` and choices, the whole way up to `main`. F5 and breakpoints in the margin work in VS Code (`tools/vscode`), and on Windows Visual Studio gets a `.pdb`.
  Without anybody at the keys it is one command with an answer in text: `orbit debug --at game.or:12 --if "hp < 0" --show wolf.hp --times 3 game.or`.
  Your own functions are left as they are written and the orbs are fast, so a game can be played meanwhile; `--deep` opens the orbs too.
  It takes the place of the call trail, and of `ORION_TRACE_LOG`, `ORION_BREAK_AT` and `ORION_REPLAY`.
- **The menu is there at once** - with `first = "menu"` in `game.config` a game shows Orion's mark and then its name and menu, and the world is made ready
  behind them. The menu moves all the while, and who plays before all is there waits only for what is left. The shaders the
  first picture needs are made first. The templates, Bramblewick and Showcase begin so.
- **A course over the hills** - `orbit new mygame 3d` begins with a course to run: a yard with a gate, a rock to climb, ledges over a valley, stars to take, a ramp
  and a ring where it ends. The kit `terrace` makes the stone in any size from a line in the scene (`terrace`, `arch`, `hills`), and
  the trees, rocks and flowers are models from Blender in `models/`, made by `tools/templates/models.py`.
- **Rock, stone and earth from close by** - `rocky` in `scenery` draws rock that has split along flat sides, with cracks, lichen and moss, and what is `outside` and the
  land of `vista` have grain down to 5 millimetres where the eye is near (`close_grain` in `render`, for a look of your own).
  `worn_rock_mesh` in `shape` is a rock with worn edges and ledges, as fine as one likes, for `fine_model`.
- **What one draws is bare** - in Bramblewick a house, a wall, a tower or a hall begins as walls and roof, and windows, doors, dormers, chimneys, lamps
  and banners stand where a hand puts them. The castle that is there from the beginning is built the same way: each of its windows can be
  taken away or changed, its stone, roofs and doors have other colours, and a road that goes through its wall opens it. `bare` in `rules` does it for any kit.
  Its yard is level and has room, no rock lies in a gate or on a road, and one walks all the way from the water.
  Ivy climbs on it from the beginning, and the right button on a thing shows all that it can be pulled in.
- **What comes is seen before the press** - in Bramblewick every tool shows what it makes: a tower, a hall, a wall or a stair as beams, moss and flowers
  as they fall, and ivy as its first shoots. Ivy follows the whole stroke and is grown in a second or two, and takes hold of the rocks as well.
- **What is made in a game is kept by itself** - `said` and `opened` in `Engine` say what of a game is worth keeping, as text. The engine saves it within a
  second of a change and gives it back at the next start, and a save it cannot read is put aside, not written over.
- **Waves on the shore, and water from below** - the lakes and seas of `vista` roll in towards the beach, rise, break, wash up and draw back, with foam that thins out, and leave the sand dark and shiny. Against rocks, cliffs and piers they rise, sink and foam. With the
  eye under the surface there is water all round, light that plays on the bottom, and the sky in a window overhead. `wash_at` in `sea` tells a program the same, and in Bramblewick the waves take the footprints in the sand.
  In deep water the button one crouches with dives (`adventure`).
- **An Orion without all its orbs** - an installed Orion may have only an outline of each orb, 210 KB for them all. `orbit` fetches what a program
  reaches the first time it is needed, once for all projects, and takes no package but the one that belongs to that Orion.
  `tools/orb_packages.sh` makes the packages. None are published yet, and the installer needs them to be: it holds the outlines and not the orbs.
- **Orbs to choose in the launcher** - every project has a button for its orbs: search, press one to have it, press again to be without it. New project has
  **Create and choose orbs**.
- **Orbs from the terminal** - `orbit orbs door key` finds one by what it is, `orbit add story` writes `use story` in the program and `orbit remove story`
  takes it out. `orbit add https://github.com/x/weblib@v1.2` takes somebody else's, held at its commit.
- **Every room in Showcase is a place** - rooms 2 to 9 were one corridor in eight colours. They are now gates of neon over a floor that mirrors, a hall
  of brick and steel under a cradle of Newton's, a cave with lava, a pool with falls, a museum, a greenhouse, a concert hall whose end wall
  dances to what is heard, and an arcade with invaders.
- **Nothing new holds up a game that goes on** - from its 30th picture a page waits for no shader: what is made ahead, or handed over by another
  core, is made beside the pictures, and smoke and fire (`vfx`) begin when the card has made what they work with. Showcase stood still 20
  times on the way through its rooms, before physics, effects and figures.
- **A walk begins without a stop** - `walk_ahead` in `adventure` makes the body and the moves of who walks on another core, and `thuds_ahead` in `thuds`
  the sounds of the steps. In Bramblewick P held up a picture for 480 ms and the first step on foot one for 45, counted in the cloud. A footprint copies the rows it
  presses and no longer the whole net of 8 MB.
- **What has no moss is not searched for it** - `by_cells`, `marks_come` and `marked_side` in `render` make two lists of what stands still, and the one that nothing
  of `Render.marks` lies on is drawn with a shader that does not look for any. 48,000 of the 57,000 stones of the castle in Bramblewick are in it.
- **The ground asks the card for less** - `country_skin` in `vista` looks its noise up (`slanted_in`, `hills_in` and `close_grain_in` in `render`) and lays one size of it on before it
  asks for the next. Counted for an RTX 3050 the card has room for 28 groups of pixels at once and not 20 by day, and for 24 and not 16 with lamps. A look of your own
  gives it `grains: Layers`.
- **A course among old arches** - `orbit new x 2d` begins with a course of light stone and moss, the Orion figure, stars to take and a ring to reach.
  It is built of parts in the new kit `arches`: `rows` is the ground, `stands = "tree"` a part of it, and the rest grows by itself.
- **Drawings and figures of outlines** - `svg` paints a `.svg` file at any size, and `cutout` moves a figure of such pieces by its joints, one move
  going over in the next. `use tiles` in a game without `main` brings ground, a runner and crates for any look.
- **Hands that hold what they climb** - the palm is to the stone and the fingers close over the edge, the feet stand on theirs, and a hand takes only
  what its arm reaches. A hand on a wall lies flat on it, and a forearm turns in all its length. `Limb` in `motion` says how far the fingers are bent.
- **A body that stays out of the walls** - who ran into one was up to 20 cm into it for a moment, and an arm 13 cm as it went along. Now body, arms
  and legs are moved clear of the walls near them.
- **A slide** - crouch at a run and the figure goes on along the ground on its behind, faster down a slope, and ends crouched or at a run.
- **Round things are round in the shade** - bounced and open light took its way from the flat triangles, and drew them as bands on a chest or a
  head. The depth picture now carries which way the model itself faces. A pass of your own that reads `depths` asks `read_seen`.
- **Figures move as heavy bodies on real ground** - a foot knows the ground where it is to land and goes over the edge of a stair, where it slid
  1.5 metres a second through it (now 0.2). Steps grow with the speed, the body leans into hills and bends, and a foot that is far off in a turn is
  lifted there. Jumps and landings go on from how the limbs went: the worst jerk was 37 cm in a step and is 22. Who falls
  puts out its hands, and gets up as recorded people do from the back and the face. The head turns before the feet, and
  `mime_looks` tells it where to look. `held_as` in `hero` is now `held_softly`.
- **Weight when it sets off and brakes** (`mimic`): the body leans ahead as it gets up speed and back as it slows.
- **Who climbs is close in to the rock** (`hero`): the hips are in over the feet, the legs bent and the feet on the holds, where the body hung almost half a metre out. It no longer lets go and takes hold again and again with its chest level with the top of a hold.
- **Over an edge it bears on its hands** (`hero`): the hands press on the edge, one foot is put down on it and the body rises over that foot. It used to go half a metre above the edge with its hands in the air.
- **Crouching and sliding under something low is calm** - where a slide ended, the figure was crouched twice and its head jumped 80 cm in one
  picture, and its head went into the front of a low roof. It now slides in, stays crouched while there is no room, ducks where the roof slopes
  down, and is stopped where not even a crouched body fits. A way through a `terrace` is round for who walks as it is for the eye.
- **Climbing with hands and feet on something** - they take hold of the edges that stand out from a rock, the arms hang straight, and the body leans to
  the hand that reaches. Only what the game says is climbed: `climbable = true` in the scene, `climbed_layer` in `physics`. Before, any wall was.
- **A figure's moves are mended in the picture** - press a figure in the editor of a game with `adventure` and take Pose. Time stands still, also at what was seen before the
  editor was opened, and hands, feet, elbows, knees, hips and head are pulled right. A hand by a ledge takes hold of its edge, or lies flat on a wall. Something of one
  move is mixed in another. It is `posture` on the thing in the scene, and one change to undo (`animate`, and `posture` for a game with figures of its own).
- **Models from Blender move in the game** - every action in a `.glb` is a movement by its name: `moves = "Walk"` on the thing in the scene, `"Attack, Idle"` for one that is
  done once before the other, and `PlayMove{to: wolf, move: "Attack"}` in a system. From one to another it goes softly. In the editor they are in the ring round the thing, each a
  small picture of itself, and the thing does what is pointed at. A ring with more than it has room for has them in rows.
- **One's own figure from Blender is the one that is steered** - `model = "knight"` on the one who walks, and it stands, runs, jumps, climbs and slides by all the moves of the
  engine, on arms and legs of its own length and with its fingers over the edge. No skeleton of a certain kind and nothing to set up (`build_of` in `puppet`).
- **Recordings in a folder, for every body** - put `wave.bvh` or `sword.glb` in `moves` and `moves = "sword/Slash"` has anybody on two legs do it, on arms and legs of their
  own length: models, the engine's own figure and the one who is steered, who walks on meanwhile. They are in the ring, and one let go over the game is there at once (`movebook`).
- **A move made by hand** - New move in Animate: pull the line of time, pull a hand, and it is a key. Keys are pulled along the line, and the way between them is soft. It can lie on top
  of a walk or a recording, and everybody on two legs can do it. It is text in `moves/name.move`, and it can tell the game when a sword strikes or a foot is set down: `MoveSays`. A window that shows a thing by itself no longer stops the game when it is made wider.
- **A window where a figure plays its moves** - Animate in the editor shows the figure by itself, with all its moves to press, the line of time, and hands and feet to
  pull. A game with nobody who walks, as Bramblewick, has the engine's own figure there.
- **Names and lines in NVIDIA Nsight Graphics** - start what `orbit build --nsight game.or` made from Nsight, and every pass, picture, list and shader is
  called what it is in the code, and its shaders show the lines of Orion. A game built as usual has none of it.
- **A shoulder to the wall** - who is steered on into a wall at a walk sneaks along it with a hand on it, until it is steered away.
- **A steered figure falls only when the game says so** - `Figure.firm`, and `Hero.falls` for a game where a hard hit or a fall from high up throws it over.
  A step round a corner of a wall it climbed, or a landing on the ridge of a roof, could count as a hit, and it lay down for no reason.
- **Handles that are solid and quiet** - what a thing is pulled by in the editor has solid heads, shaded boxes and rings without seams, with a
  darker edge that is seen on snow and fire alike. A ring is there on the half turned to the eye, an arrow at the eye fades out, the
  handle in hand stands alone, and a turn shows how far as a piece of a cake. The white round in the middle pulls along the ground.
- **DLSS, FSR, pictures in between and Reflex** - on Windows NVIDIA's DLSS (and DLAA) or AMD's FSR 3.1 makes the sharp picture out of few pixels, FSR shows pictures between those
  that are drawn on every card, and NVIDIA's Reflex shortens the way from the hand to the screen. A game says it under `picture` in `game.config` (`upscaler`, `detail`, `between`,
  `reflex`). Their libraries lie beside the game (`ORION_UPSCALERS`, see `gpu`), and their marks are shown by themselves. Without them all is as before.
- **A ring round every thing in the editor** - a press on a thing in the picture opens a ring with what can be done with it: copy, turn, raise, sink, hide, lock, remove, and what the
  tools have for it (`about` and `does` in `Tool`): what is built has its styles there, as colours, and `Ask AI` is a field beside the thing. The right button does it for all that are chosen.
- **All there is to take, in one ring** - Space in the editor opens it in every game: the pens, the brush, things to put where the mouse is, Ask AI, undo and the rest. A tool
  has its own there with `offers` and `takes`, which take the place of `wakes`.
- **The editor in a game with a way of its own** - a game that builds with its own hand can be changed in the engine's editor too: `told` in `start_game` says its
  things as a scene, and what is done by hand is one change to undo. Its own pens lie in the ring that Space opens (`to_game` in `Tool`).
- **The settings of a PC game, in every game** - brightness and contrast with squares to set them by, shadows, bouncing light, reflections, haze and glow one by one,
  every group of sounds the game has, one sound for both ears, quiet while another window is used, less shaking and fewer flashes, run by one press, and the language of the menu.
  A row is only there when it does something: the orb `gentle` tells that a game shakes or flashes. `Stage.effort` takes the place of `Stage.detail`.
- **The window, the card and the loudspeakers in the settings** - the window's size, which screen, V-sync, how many pixels are drawn, how much of the
  card's memory the game has, and where it is heard. A new size or screen goes back by itself after 12 seconds unless one says that it is well.
  New are `window_displays`, `window_to_display`, `window_resizes`, `show_in_step`, `card_memory`, `sound_outputs` and `hear_through`.
  A game that began in the whole screen while it was loading was stretched, and the mouse pointed beside: it now asks the window for its size.
- **A page of settings for every game** - the menu of `engine` has them in categories, as tabs at the top (`tabs(.., lined: true)` in `ui`), with headings, a place to search, what each is good for,
  a mark at what is changed and "Restore defaults". A game or an orb adds one with a line in a system `-> list of Setting`, and it is kept, put to use and
  found by itself. A name that changes nothing does not build. `adventure` brings those for the mouse and the camera. The keys of all `actions` and `modes` are chosen there too, by pressing them. `settings_view` in `widgets` takes the place of `settings_form`.
- **What one can do with a thing is one line** - `deed_values("Embers", "Effects", {"coat.glow": "3"})` in a game or an orb is in the ring round a thing, in
  the ring that Space opens and in the search. It is seen in the game while one points at it, and numbers are pulled out of the ring with the hand. F2 opens all of the editor.
- **Several scenes open at once** - as tabs in the editor, each with its own changes to undo and its own view. The ones that are not seen rest or go on, and what
  is copied in one is pasted in another (`tabs`).
- **A page for mods in every game's menu** - `mod_page` of the orb `modmenu` is where the player turns mods on and off, chooses which holds where two
  change the same thing, and finds more in every place the game knows. A game gives it in one line, `menu_places()`, and any orb can bring a page
  to the menu the same way. What the player has built can be given away there, as a file to a friend or to a place such as mod.io, with a photo of it.
- **Mods may hold code, in a locked box** - the orb `lockbox` runs rules that a stranger has written, in a small Orion that is read as text. They reach
  only what the game lends them by name, never files or the net, and always come to an end: each run has so many steps, and long texts and lists
  cost by their length. What goes wrong has not been, and the line is told.
- **The open editor takes half as much of a picture** - rows and boxes are worked out anew only for what has changed.
- **See it by itself** - a tool can show a thing in a window of its own while the game goes on, turned with the hand and brought nearer with the
  wheel: `preview` and `studio`. A deed in a ring can have such a window beside the ring while it is pointed at (`with_preview`).
- **The Library in games that draw by themselves** - Bramblewick has towers, halls, walls and houses to drag in, and the Material panel has its
  pictures there too. Undo in the editor goes on with the game's own steps when it has none left (`editor_undoes`), and says nothing in red.
- **Faster hands in the editor** - Shift and pull chooses all in a frame, digits typed while one pulls say just how far, Esc puts it back, and Ctrl D goes on as far as the last copy was moved.
- **A template from a thing** - Template in the ring round it, and Change all gives what one of them says to every other of its kind.
- **A finished game from the editor** - for Windows, the web or Android, from the search or the ring under Space, made beside the game that goes on.
- **A scene is never half written** - what the editor changes comes in the file all at once, so a program or a computer that stops in the middle leaves the scene as it was before. While the hand pulls it is
  written twice a second and not in each picture.
- **Large scenes in the editor** - a thing is pulled among ten thousand without a hitch (one picture took 830 ms and takes 27, and undo 550 and now 27, on the same machine): only what was
  changed is read, compared and stood anew. The open editor lays its tools out ten times a second when nobody touches them, which halves what a picture costs.
- **Comparing costs less** - two long texts are compared where they lie, `starts_with` and `ends_with` read no more than they have to, and `x is none` asks only which of the two `x` is.
- **Forms by their pictures** - the ring that Space opens shows a ball, a box, a block and a tube as they look, and no longer three alike.
- **Down on the ground, also on a hill** - what is pulled in the editor follows the slope, and End, or Set down in the ring, puts each of what is chosen on what is under it. Ctrl A
  chooses all, and Ctrl Shift A all that are alike.
- **A thousand things at once** - moved, copied, grouped or removed together in the editor, the scene is read once and not once for each: a thousand took 11.8 s and take half a second,
  and a picture while they are all pulled took as long and takes 0.13 s.
- **A thousand things under one** - one of a thousand in a group is pulled as if it stood alone: only its own lines are read again. A picture took 102 ms and takes 19, undo 70 and now 26.
- **Values in files are read and written faster** - what the compiler says of a type is looked through once and not for each value. A thousand things that are undone together: 508 ms and now 105, and the hitch when a hand lets go of them 540 and now 138.
- **A thousand things pulled at once** - 80 ms a picture and now 45, in a page: a number is put in the place of another without reading the file around it, and a page reads a decimal itself in place of asking the browser.
- **A pull costs what is pulled, not what the scene holds** - one thing among 10,000 in the editor, in a finished page: 14.4 ms a picture and now 4 to 5. The scene's
  text is compared 16 bytes at a time and never copied for it, the names are looked through only when one is another, and only the boxes of what moved are worked out.
  A thousand things at once: 48 ms and now about 4. The one in the hand is written in each picture, the others are only seen where they
  will stand, and are written when the hand lets go. The panes are written anew ten times a second while the hand pulls.
  One thing with a thousand under it: 36 to 49 ms and now about 5.
- **Numbers become text 50 times faster** - one with a few decimals is written from its digits, the same as before: 40 ns where it was 2,000. Saved games, scenes and `"{x}"` have it.
- **Only the picture** - Tab puts all of the editor's tools away and brings them back.
- **What stands still throws the shadow it had, in all weather** - `render` took every list that was told of the weather for one that moves, and drew the
  shadows of a whole castle anew in each picture. It now asks what the form of a list reads. A lake works out what it mirrors small and
  as if it lay still, and its waves bend that (`Copies.mirrors`), and water at the height of the sea carries no ice.
- **Tools in a ring round the hand** - `toolbelt` lays the kinds in a ring, and the tools of the one that is pointed at in a ring outside it. The way
  from the middle points, so nobody has to hit an icon. `open_ring` lays one round a thing that is pressed and leaves the game the mouse.
  The arrows of `handwork` are seen only near the hand (`near_hand`).
- **Mountains without stripes** - split rock in `vista` shows its small sides close by and only great ones far away, and each leans by a chance of its own.
- **The sound first among the settings** - the menu of `engine` begins with how loud all is and each group of `sound: groups` in `game.config`.
  Rain, wind and thunder are played in the group `weather` (`thunder`).
- **Bramblewick is the castle one builds on** - `games/bramblewick` is the page with that name, and `tests/speed/shaping` is gone into it. The older
  game there is gone. It is where new parts of the engine are tried. `page.py` beside it makes the page for claude.ai.
- **A game rests when nothing happens** - `screen: most` in `game.config`, and in the menu, is how many pictures a second there may be. A menu goes at 60, and at 30
  when it is let be. A window behind the one that is used goes at about 60, and one that is minimised or covered takes 15 turns a second and draws nothing, while time,
  sound and play over a net go on (`window_at_most`, `window_eases_to`, `window_rests`, `window_is_seen` in `window`, `no_picture` in `gpu`, `nobody_looks` in `play`). `ORION_AWAKE=1` turns it off for measuring.
- **Firs with boughs** - `fir` in `flora` is light enough for whole forests, and `tree_kinds` in `woodland` puts it where the land has a fir.
- **Fog lies over water too** - `country_lake` in `vista` takes the mist, as the shores beside it do. In kit `castle` nothing dark
  stands over the teeth of a drum, and what fills a tower goes up with its top (`scaffold`). A night is a little less blue.
- **A night is blue and a dusk violet** - `painted_light` and `painted_mood` in `skydial` light the shade so that one sees in it. Grass does not
  stand in rows (`turf`), a wood has lindens, `linden` in `flora`, some of them apricot (`woodland`), and in kit `town` tiles lie as a hand
  laid them and `"keep"` is a round house in plaster, with a door, windows and a pointed roof, that a wall may begin at.
- **What is on the screen is said in files, as the world is** - `ui/purse.ui` beside the game has a `panel` with `words`, `button` and
  `slider` in it, what each `says` and which event it `sends`. It is in the game by lying there, reads the game's singletons by name, and is changed
  while the game runs. A mistake is told with its file and line. The templates, the guide and the examples are written so.
- **Mods are looked for and chosen inside the game** - every place that mods come from can be searched by the same calls, and what the
  player chooses comes in at once. The orb `curseforge` is a third such place, beside `modio` and `workshop`.
- **mod.io, for mods in a game sold anywhere** - the orb `modio` signs the player in with a letter and a code, lays what they subscribe
  to among the `mods` of the game while it goes on, and shares what they have made. It is another place behind the same calls as
  Steam's workshop, and a place can now ask the player something first. `outside` sends forms with files in them and fetches large files.
- **What players make, shared through Steam's workshop** - the orb `workshop` lays what the player subscribes to among the `mods` of the game while it
  goes on, and shares what they have made from inside it. `mods` knows any such place by the same few calls (`ModSource`).
- **What a game opens for mods has a version** - `rule_mods` says which files mods may change. One made for another version, or with a file
  that the game never reads, is told instead of failing in silence.
- **The mouse and the keys follow what is on the screen** - `mouse = locked` in a game hides the mouse and lets it turn the view, as the 3D template
  does. A part in `ui` that says `takes = mouse` or `takes = all` gets it, and gives it back when it is gone. `modes` are what one does for a while,
  on foot, driving or building, each with actions of its own (`doing.now = "driving"`). Escape, F12, the editor, another window and a held Alt let the
  mouse go. On Windows it is read as its own counts (`WM_INPUT`).
- **Long lists, pictures and dragging are said in `ui/*.ui` too** - `list` makes only the rows that are seen, `image` shows a .png or .jpg that
  lies in `ui`, and `drags = item.name` on one thing and `drops = PutOn{slot: i}` on another sends the event with what was dragged.
- **A changed `.ui` file is seen at once** - under `orbit run` another text, size, edge, tone or colour stands in the running game within a tenth
  of a second, as a changed scene does. What is code in the file comes with the next version, some seconds later.
- **The screen costs what has changed** - what stands outermost in a view is laid out and painted again only when something in it is
  another: 448 parts at rest went from 1.5 ms a picture to 0.15. Every game with `engine` or `flat` has it, and `ask_kept` in `ui` gives it to a program without them.
- **An argument by name that is of the wrong type is told by its name** - and at its own line, not as "argument 34" at the call's.
- **The editor looks straight from above, from the front and from the side** - at what is chosen or at what one saw, nearly without
  perspective and past what stands in front, and places to look from are kept between runs. An AI asks for `eye above`.
- **The scene tree is worked in directly** - the right button on a thing brings up a menu: look at it, rename, duplicate, copy, hide, lock, group,
  move out, delete. What is `locked` in the scene is passed by the hand in the picture, and an eye in the tree hides and shows. Rows are pulled to another place, or into another thing, and what is moved stands where it stood in the world. For programs:
  `step_to` and `step_named` in `bridge`, `add_before_in_config` and `rename_in_config`, and in `ui` `drop_beside` for lists that are put in order
  by hand and `ready_to_write` for a field that is written in at once.
- **A model from Blender is a file in a folder** - `models/fox.glb` beside the scene is `model = "fox"` in it, with its own colours and
  pictures, and stands in the editor's Library at once. Saved again, it changes in the running game (`engine`). Let go over the window on
  Windows, or over a page, it is put there by itself.
- **The editor's search opens the documentation** - `learn`, or `learn` and a name, under `orbit run`. `orbit learn` with the same
  `--while` shows it from the one that is there already.
- **Moss on one house no longer costs on every hill** - what is left on things with `Render.marks` is looked for only where
  some lies (`Copies.balls`, `are_marked`), snow, ice, puddles, leaves and ash only where the ground has any, and water far
  away only as it looks from there. A look of the ground is made without them for days when none lie anywhere (`idle_ground`). By one card's own count the ground without them is a quarter of the work.
- **Things are pulled in steps** - a magnet in the editor's header, or Ctrl while one pulls, moves, turns and sizes by even
  steps, and puts what stands on something close to the side of what it comes near.
- **The editor's places are docked by hand** - a tool is pulled by its tab and let go in the middle of another place, to share it, or
  at one of its edges, to split it; where it would go is shown while it is held, and the desk is kept to the next run.
- **The launcher has a look of its own** - it wears what the editor wears: a menu at the side, each project with its picture, what
  kind of game it is and when it was opened last, search, and pages for templates, the engine, what there is to read and settings. `title` and `kind` in
  `Orbit.toml` are what a card says.
- **A tool has an icon by what it is for** - the new orb `icons` holds Orion's icon library, and the editor, the tools at the
  hand and F12 draw from it. `tool("Water", ...)` has the icon of its name, and `sign: "water"` says another.
- **`orbit test` tests what is there while one works** - tests are built as `orbit run` builds, with the bridge, the inspector and
  the editor in them. Fifty tests of those had said ok for as long as they had been there, without doing anything.
- **Land glides after the hand** - ground that is raised, dug or undone moves in every picture (`vista`) instead of taking a
  step each time new squares are made, and the trees on it no longer cost 10 ms a time. A house that is pulled does not lay the
  road beside it again (`terrain`).
- **Scenes have colours in VS Code** - `.scene`, `.plant`, `.effects`, `.tune`, `.style`, `.rules`, `.icons` and `game.config`:
  things, names and fields each have their own, and in a map drawn with signs so do earth, stone and air.
- **A change in a game is seen at once** - under `orbit run` the compiler stays, makes only the changed functions again and
  links them before the rest. From saved to seen: 1 second in a small program, 2.5 in the 3D template (20 before).
- **The games are played before anybody else plays them** - `tools/play_test.sh` presses this and that for minutes in each,
  as on a telephone and as on a computer, and tells the picture, the place and what was pressed when one stops. Each night
  `hunt.yml` plays longer and another way, and feeds the compiler 20,000 damaged programs.
- **A program that only grows says so** - under `orbit run`, when it has held more every ten seconds for four minutes, in the
  program or on the graphics card.
- **The program's own work is counted** - `tools/speed_test.sh` counts instructions and not time, so that an editor that costs
  twice as much is a red gate on every computer.
- **Programs with text on the screen do 5 to 17 % less work a picture** - what fonts remember lay where others held it, and
  then the compiler could lend nothing anywhere in the program.
- **The game goes on when the code changes** - under `orbit run` the scene was stood in the game again each time, so whoever
  walked about was back at the start. Now it is only done when `stand` or the scene has become another. What can be undone,
  the open editor and what is chosen in it are there after a change too, and in the templates one stays where one is.
- **No saved game is written over because it did not open** - the first `save_game` sets the old one aside, as
  `Island/evening (not opened 1)`. `start_game(.., changes: [..])` says what a game kept by an older version does not know of,
  and a text that is opened as a game is refused instead of giving a new one.
- **A field may have a value of its own** - `type Hero: name: text, hp: number = 100`, and `Hero{name: "Ada"}` is enough.
  `Hero{name, hp}` is `Hero{name: name, hp: hp}`.
- **`loop while hp > 0:`, `loop i in 0 until n by 3:`, `loop i in n to 0 by -1:`, `loop (name, hp) in pairs:`**, and
  `loop c in word:`, which gives a character at a time.
- **More is asked in one arm of `choose`** - spans, `1 to 9 then`; several values at once, `choose (a, b):` with
  `(some(x), none) then`; and `ball(r) | box(r) then`. A case that is left out is refused by name. Numbers and texts
  without a `_ then` whose answer was used gave 0 without a word.
- **A text over several lines** between `"""`, without the indent of its last line, and `\u{1F600}` for a character by number.
- **A function without a name may have several lines**, also inside a call. Constants may be worked out from the ones before
  them, `1_000_000` is a number, and `edit a, b = pair` takes a pair apart in names that change.
- **`sorted(xs)`, `sort_by`, `max_by` and `min_by` take a list of anything**, and `remove_at` and `insert_at` are in `list`.
  `read_line()` in `os` answers the next line somebody writes.
- **A game comes into sight when it is ready** - every game on `engine` has a loading screen, Orion's mark, whose way is lit as
  things come, and nothing pops in afterwards. `loading:` in `start_game` gives it a picture, lines to read or a drawing of its
  own (orb `loading`), and `note_pending` in `pending` is how anything says that it is not there yet. In a page the mark is
  there while the program is fetched, for every program with a window.
  It goes on being made behind it also on a screen with more than 60 pictures a second.
- **What is written as in another language is told the way it is written here** - `elif`, `&&`, `||`, `!`, `**`, `x in xs`,
  `while` on its own.
- **`ui` has all one expects** - fields of many lines with undo, words and marking, secret and locked ones, and ones that say what
  is wrong; lists that open and are searched, ticks, radios, steppers, sliders with two marks, days and colours; menus in menus
  and menu bars; views split by an edge that is dragged, scrolling sideways with a finger that throws, foldouts, links in text,
  text to copy. The new orb `controls` has tables that sort, trees, pages, dialogs and notes. `tests/page/parts.or` shows it all.
- **The menu lies over the game** - every game on `engine` starts where one was, and behind its menu the picture goes soft and
  dark with a few faint stars, made by the orb `overture`. `begins` in `start_game` are ways to begin a new game, each seen behind the list
  while it is pointed at, and a game with `keeps` keeps them beside each other: "Open" has them all.
- **Paint samples round a house** - the orb `samples` lays what a thing can be made of in an arc round it, worn while the hand is
  there; `town_samples` in kit `town` has them for walls, houses, roads and fences.
- **Photo mode has light, colours and a focus frame**, and every dial glides to where it is set.
- **A window may draw its own top** - `window_own_top` takes away the system's title row, and the window is still dragged,
  maximised, snapped and pulled at its edges. `top_button_at` and `window_does` are for the buttons. The launcher has one.
- **`orbit launch`** - a launcher: your projects and the examples as large cards, to start on this computer or on a
  phone, and new projects from the templates. A button gives the same command as one writes in a terminal.
- **`orbit phone`** - the game on a phone on the same wifi: scan the code it shows. The page follows the code, a fault
  on the phone is said in the terminal, and `--app` hands over the Android app instead.
- **`tls` and `qr` orbs** - what a server says for a browser to call its page secure (TLS 1.3, for the own network), and
  an address as a square that a camera reads.
- **What a hand builds is heard** - the orb `tinker` gives a knock for each piece, a thud for what is set down, a rumble while
  land rises, a stroke for the brush and air when the camera turns. `hear_craft` hears all that a hand of `craft` does, and
  `orbs/tinker/hand.tune` is the text that says what each sounds like. `with_dial` in `sound` turns a dial before it is played.
- **The year goes by** - the orb `seasons` lets a year pass over the weather of `weather`: leaves come, turn and fall, flowers
  rise, cherries bloom, grass yellows and lakes freeze until they bear. `scenery` draws it, with sandstorms and lakes, and
  `thunder` lets rain sound of what it falls on.
- **What is on the graphics card is given back by itself** - a list or a picture nobody has any longer is let go of before
  the next picture, as every other value is. A level begun anew left 84 MB behind each time. `forget` is only for giving
  back at once. `kept_now()` counts what the card keeps, and `tools/memory_test.sh` is red when a game goes on taking memory.
- **A program knows its own types** - the orb `mirror`: `fields_of(monster)` tells the name, type and value of each field, and
  `change_at(edit game, "monsters[3].hp", "40")` changes one, or says why not. The compiler writes the way into the types that
  are asked about and nothing for the others. `inspect` and `language` read types with it. `all_choices(Colour)` is a list of
  all that a choice may be.
- **`xs[i].x = v`** - a part of a part is written where it lies, however deep: `m[a][b] += v`, `p.xs[i].at.x = v`,
  `grow(edit xs[i])`, in tables too, and without copying the list. A write to an item of a name that is not `edit` is refused,
  as one to a field already was.
- **A lambda is told its types by what it is handed to** - `keep(words, (w): length(w) > 3)`, `each(people, (p): p.name)`.
  `iter` takes functions with types, so a wrong one is refused at the call. Where the call cannot tell, the place its answer
  lands in does: `one: Tool<Has> = Tool{..blank(), view: (w): w.has.name}`.
- **A line after `resume(v)` is refused** - it never ran, and nothing said so.
- **`fs[i](x)`, `adder(1)(x)`** - what an item, a table or a call answers is called where it stands.
- **Tuples and functions of fractions are kept anywhere** - `list of (text, number)`, `table of (number, number)`, a tuple in a
  field or as the answer of an `edit` function, `maybe function(number) -> number`, and a function in a choice of one's own.
- **Systems on all cores** - a `system` that changes only its own thing goes on every core by itself, with the same answer as on one. Events of a
  kind are heard together, `all(..)` is gathered once for all that ask for it, new things come a component at a time, and what few things have
  is passed by. With 100,000 things: a heavy system 46 to 12 ms, 100,000 events 24 to 4, and a hundred events that each look round 407 to 5.
  `remove_component(edit world, me, poison)` takes a component away, and `now.clock` no longer drifts in a long game.
  A turn of a `loop parallel` may walk a stretch of its own, `loop i in turn * k until (turn + 1) * k`.
- **Things are born three times as fast** - `spawn(edit world, Entity{at: some(p), life: some(5)})` lays each component in its place without wrapping it up first: 100,000 things
  with nine components in 25 ms in place of 80. A small function with a variable of its own, as every system that moves something is, stands in the loop that calls it, and
  four numbers are reckoned at a time.
- **`p.xs = append(p.xs, v)` two and a half times as fast** - a list in a record is written in where it lies, when nobody else has it, and a list or a record that is handed on
  with `edit` costs next to nothing. All that is born, sent and gathered goes that way: 100,000 things are born in 15 ms, before 25, and gone in 3, before 7.
- **What moves goes three times as fast on a core** - a loop such as `at[i] = add(at[i], scale(speed[i], dt))` goes through x, y and z as one row of numbers, four at a time.
  And a loop that takes 0.05 ms or more is shared by all cores, before 0.1. 100,000 things move in 0.08 ms, before 0.12.
- **`when life is added`, `when life is removed`** - a system that runs once for each thing that gets a component, or that had one, with what it
  had. Each system is measured under its own name in F12. And the way from the systems to the picture: 10,000 things that move cost 0.7 ms a step in a whole game, before 15.5.
- **`examples/ten_coins`, Tio mynt** - a small whole game in one file: ten coins, a clock, a round won or lost.
- **F12 in every program with a window** - the orb `devtools`: parts of a menu are pointed at and tried otherwise, a picture's
  time is taken apart, memory that only grows is told of, and the log and the dials are there. `orbit run` and `--live` lay it
  over the program, which writes nothing itself. What is handed over never has it.
- **`orbit run --state`** - all that the program keeps from one picture to the next is under F12 too, State, to be opened like a
  tree and changed while it goes on. It takes the compiler longer, so it is there when it is asked for.
- **What is slow or wrong, the worst first** - F12, Worst, in every program, and `orbit worst` as text while it runs: what each look takes on the
  card by itself, what each `measure` takes, stops, errors, memory that only grows and what flickered in the last `-- flaws`, each with the
  file and line where to mend it (orb `blame`). `speed(true, each_look: true)` in `gpu` gives the card's part, also in a page, and a page with a
  database tells all of it by itself.
- **A misspelled name is told the nearest one** - "`playr` is not declared here; did you mean `player`?" - and a function
  handed on without a `use` is told which orb has it. Errors of two types, of what is left over on a line and of what
  cannot be written to say more plainly what to do.
- **`scene.Thing`, `scene.load(..)`** - the orb is said where the name stands, so one file can use two orbs that call a
  type or a function the same. `use scene (Thing)` still says it for the whole file.
- **`measure "find paths":`** - times the lines under it, also in `loop parallel`. The measuring ends whichever way they are
  left. With `log_number` and the log lines it makes one recording: `orbit run --record game.or` ends with what took the
  longest and writes a file for ui.perfetto.dev.
- **`wind = dial("wind", 3, 0, 10)`** - a value in the code that is turned while the program runs, with `dial_switch`,
  `dial_choice` and `dial_press` beside it. The orb `palette` finds them with F2 or a small button, by any part of their
  name, together with what takes time and what the log says; it remembers what was turned, and compares the values of one
  in turns with a table at the end. `orbit ask dial wind 5` does the same from a terminal.
- **`orbit measured`** - a program in a window leaves behind what it measured: pictures a second, the program's and the card's
  time, comparisons, for its last five runs. Nobody has to be there or take a picture of the screen.
- **The engine measures itself** - physics, sound, files that are read, looks that are made, each system of a game, the
  program's memory and every pass on the card are in the recording.
- **The meter is a few letters and no box** - `60 fps`, small, at the top right, right on the picture, in windows and pages alike, and never
  over the loading screen. Whoever plays shows or hides it in the menu, Settings, **Show the speed**, now in a page too; its numbers are sent
  just the same. `data-meter="hidden"` begins without it. `over_picture` in `ui` gives any text that thin dark rim.
- **A page tells how fast it goes by itself** - an artifact that has a database gets the meter's numbers there, answers what is
  asked in it, also with a picture, and keeps what the page adds with `orionMeter.send`. Nothing is sent anywhere else.
- **`orbit run game.or -- flaws` finds what is wrong in the picture** - it stands still, walks, turns and moves things, as on a
  computer and as on a telephone, and says what flickers and trails, where, and which part of the drawing it comes from.
  The dial `picture` shows only the light, only the shadows, only dark corners or only light that bounces.
- **A game that says nothing gets what suits the device** - `new_render()` draws less light where the card is late, and tries
  more of it again when it keeps up. `Render.goal` is how many pictures a second it holds, 60 unless a game says another, and
  `drawn_as` says how it is drawn now.
- **`noise_in`** - noise for a look that is looked up in a picture and not worked out for each pixel. All that `mini` paints
  uses it.
- **A field without a name is as wide as it can be** - in `ui`, `field("", ...)` writes over all of its width.
- **`engine` draws what stands in a scene** - forms, materials, glass, skin, words and light are written in the `.scene`, and
  the game needs no drawing of its own.
- **`examples/showcase`, Orion Showcase** - what the engine can do, in numbered stands with a slider, their text to change
  and what they cost the card. One walks between two rooms, materials and light.
- **A page can say how long the graphics card took** - `gpu_told` answers there too when the program asks for it.
- **`engine`, one way to start a game** - `start_game` takes the game's own value and a list of systems, and does the rest:
  steering with keys, pad and fingers, menu, settings, sound and saving. `docs/ENGINE.md` tells how a game is put together.
- **`examples/arena`** - a small whole match to begin from: two heroes, one lane, towers and a heart to break. With it the kit
  `critters`, painted figures that were the table's own.
- **A project may be several files** - `use heroes` takes in `heroes.or` beside the program, when there is an `Orbit.toml`.
  What the project calls something goes before what an orb calls the same.
- **The meter tells what is dear** - "Measure all" leaves out one part of the picture at a time and says what it cost.
- **A phone does not pay for light that is not there** - looks without marks, lamps and soft shadow edges are made beside the
  whole one, and used in scenes that have none.
- **A page with many figures starts sooner** - the browser reads its .jpg pictures, shaders that are asked for twice are
  made once, and the meter tells what the start took: fetching, the program and the card.
- **`examples/embers`** - the winter fire: a ride through a dense wood in the mist to a market town at dusk, where one gets off
  and lights the fire. With it `kits/vale`, a valley with a path, and `kits/saddled`, a horse with saddle and bridle.
- **`gathers` in `throng`** - something begins, as a dance: those near who can come to it.
- **Clouds, dusk and night on the island** - `examples/island` has the sky of `heaven`, made by its weather, and three
  times of day in the menu. The lanterns of the village and the town are lit from dusk on.
- **One hears who walks** - `footfalls` in `motion` says which feet were set down since the last picture, how hard and
  where. On the island grass, stone, wood, sand, mud and water sound each in their own way.
- **A bomb on the island leaves its marks** - soot on the ground, soot and cracks on the walls near it, until rain has
  taken them.
- **Who lives on the island moves as real people did** - `examples/island` holds everybody by the recordings of `mimic`,
  and who walks into somebody no longer stops in a cloud of dust.
- **The island lies in a sea that rolls** - `examples/island` has the sea of `sea` all round it: it follows the
  weather, one swims and dives in it, and what is thrown out there floats.
- **`"island"`, a line of `terrain`** - a ring with open sea far out from it, and the land inside left as it was.
- **The island's houses, walls and cave are heard** - `hear_walls` asks its bodies, so a house dulls what is behind it
  and the cave rings by its own size.
- **Light bounces from farther off** - round the blocks that light bounces between lies a second set, four times as large each
  way. A red wall far down a street reddens the ground before it, for some two more drawings in a picture.
- **`steam` orb** - the Steam on the player's computer: friends, rooms and invitations, play through Steam's own net without
  a server or a port, achievements, counts, leaderboards and files in the cloud. Valve's library is the maker's own copy, found
  through `ORION_STEAM` and laid beside the game by `orbit package`. Without Steam the game runs as usual.
- **`lit_leaf` in `render`** - `lit` for leaves and straw that the sun shines through, with the shadows asked once for both.
  `tree`, `turf`, `scenery` and `oldwood` draw with it.
- **`in_bundles` and `bundles_of` in `detail`** - 32 pieces of a model told of as one.
- **`orbit map`** - what a name is, what it uses and who uses it, in a few lines and read from the sources when it is
  asked. An orb tells what it offers, and other words are looked for in names and comments.
- **`oldwood` kit** - a dense old spruce forest without end, measured from real trees, plants, logs and stones: say how high
  the ground is and how open it is there, and it answers what stands around the eye. `examples/oldwood` is a place in it.
- **`crown_in_pieces` in `detail`** - `in_pieces` for trees and bushes: a leaf becomes two triangles some way off, and a
  spruce of a quarter of a million triangles is five thousand from a hundred metres.
- **`inventory`, `quest` and `dialogue` orbs** - what a game has, asks for and says stands in texts that are checked when they are
  read. A bag stacks, weighs, wears, makes, trades and finds. A quest follows what happens by asking the game for numbers by
  name. A talk picks the line that suits how it is now. None knows of the others, and a game takes the ones it wants.
  `examples/errand` is a small evening on an island with all three.
- **Keys of one's own** - `give_key`, `key_for` and `keys_chosen` in `steer`, and `a_key` in the settings menu of `widgets`. The
  action that had the key gets the old one, so none is left without.
- **`vfx` takes effects as text** - parts, blows and lamps in a few words each, changed with `learn` while they go on. A mote
  lets others be born where it flies, lands or dies, and there are bands of light, models and forms to gather in. All motes
  lie in one list that the card moves by itself, up to a million. `new_vfx(plain: true)` is the light form without air.
  `sorted` in `own_effect`, `cloud_corner` and `cloud_paint` are gone. `examples/effects` is a page to try it on.
- **`mods` orb** - a player puts a folder or a .zip beside the game, or drops it on the page, and it changes settings,
  words, looks, sounds, models and rules. In an order the player picks, each with a switch, and told in plain words when
  two do not agree or one is broken. A mod is only read: it reaches no file, no net and nothing of the machine.
  `examples/magic` has four.
- **`laid_over` in `config`** - one text over another that says only what differs. Faults are told with the name of the file
  they stand in.
- **`files_in`, `folder_beside`, `given_files` in `assets`**, and **`read_zip` in `ship`**.
- **A design system in `ui`** - one `Theme` decides colours, corners, frame, surface, room, letters and movement, and can lie in
  a file that the compiler checks. Everything makes its own room from what is in it. `cut_short` and `theme_faults` say what
  has no room or cannot be read, `clearer`, `calm` and `size` are the player's. `add_font` takes the place of `with_fonts`.
- **`widgets` orb** - a bag, a talk, meters, tasks, a compass, notices and a settings menu, each made from the game's data.
  `examples/looks` shows one game's menus as stone, neon, a storybook and candy.
- **`language` orb** - what a game says stands in files, one for each language, and changes while it runs: plurals and
  gender, numbers, dates and the clock for 47 languages by Unicode's CLDR, the next language where a line is missing,
  recordings and subtitles that follow, and `line_faults`, which finds what is missing before the player does. The unused
  orb `words` is gone. `examples/menu` speaks seven languages.
- **Text from right to left** - `typeface` orders lines with both directions by Unicode's rules and joins Arabic letters, and
  `ui.mirrored` turns whole menus around. `add_letters` gives menus fonts to look in when the first one lacks a letter,
  and Chinese and Japanese are broken where they may be. `tools/font_for.py` makes a font with just the letters a game uses.
- **A film in another language** - `with_lines` in `film` changes the words and their lengths in the middle of a line.
- **`grip` orb** - what the hands feel: `shake`, `glow` and `push_back` for DualSense, DualShock, Xbox pads and telephones, each
  doing what it can. Also the touch pad, how a pad is turned, its battery, and what its buttons are called.
  `examples/grip` is a pad to try it all on.
- **`window`** reads pads on Linux and Mac too, and DualSense and DualShock as they are on Windows. Fingers on a Windows screen
  come one by one. `turn` tells how a pad or a telephone is turned, and `steer` aims with it.
- **`brawn` kit** - a person of 46 muscles a side in any pose of `motion`, whose muscles work out from the pose and from what is lifted
  what they have to do. `examples/brawn` lifts, squats and runs, and `tools/brawn` lays the muscles under the skin of any body.
- **Light bounces from farther off** - round the blocks that light bounces between lies a second set, four times as large each
  way. A red wall far down a street reddens the ground before it, for some two more drawings in a picture.
- **What moves is as steady as what stands still** - `Copies.went` (`own_going`) lets a list say where it was in the picture
  before, and `render` keeps what that takes. Hair that sways flickers a fifth as much; trees, fur,
  people, crowds and figures from Blender do it too, and what has the usual form needs to say nothing.
- **`stream` orb** - pictures and models that are small at first and get sharp when somebody comes near, within a set
  amount of the card's memory. A page shows its first picture after a few megabytes, and nothing stops while the rest comes.
- **`embed beside "bark.jpg"`** - a file that goes in a folder beside the program and not into it. The answer is the path to it, for
  `want` in `assets` or for `stream`, alike in a window and in a page.
- **`texels` orb** - pictures packed on the card, BC7 and BC5 or ASTC and EAC. It was a part of `material`.
- **`open_jpg` and `jpg_rows`** in `jpg` - a picture read a few rows at a time.
- **`extras` orb** - crowds of people from Blender in clothes that can be mixed. The card works out their movements, in five
  finenesses by distance: 7,500 people take 10 ms a picture in a page. `examples/bustle` is a market day.
- **Something to do in `throng`** - `Spot`s say what can be done at a place, and people find a free one, go there and do it.
- **`villagers` kit** - men and women of a medieval town, no two alike.
- **The sun's shadows in `render` are sharp both near and far** - four rings round what the eye looks at, each coarser
  than the one within, and an edge that is wider the farther the shadow falls. What stands still is kept and drawn
  anew only when a ring moves along. `far_shade` holds the shadows of clouds, and `near_shade` all the rest.
- **`copy_part` in `gpu`** - moves a part of one picture to another without drawing.
- **`marks` orb and `Render.marks`** - what is left on surfaces: bullet holes, blood, paint, mud, moss, soot and cracks,
  on whatever is there and with no change to it. They have height, shine and drops of their own, moss grows with
  `much`, and each place asks only the marks that reach it. `examples/marks` is a yard to shoot, splash and overgrow.
- **`aside` orb** - work another core does while the program goes on: a thread natively, a worker in a web page, with the
  same code and the same answer. `make_aside` in `roam` makes a country that way and `vista` does it by itself: on a
  trip in a page a picture takes 3.2 ms of the program instead of 5.1, and 39 squares are missing instead of 224.
  What is large is sent once, and after that only what has changed: gliding over the continent takes 8 ms a picture
  instead of 14, and the worst of them about 40 instead of 110. Its towns, roads and goods are made that way too: on the
  way to the next town a picture takes 5 ms instead of 12.
  `path` makes its map and finds its ways on other cores, and gives the same answer every time.
- **`dress` orb** - fills a street, a yard, a room or a glade with things that stand where somebody would have put them, from
  rules like `by wall: crate 3, barrel` and `on crate: jug`. **`playset`** has 37 goods for it and rules for markets, homes, farms
  and forests, and the towns and woods of `examples/continent` are dressed with them.
- **`playset` kit** (`kits/playset`, needs `use playset`) - houses, town walls, castles, mills, trees, wagons and folk that look like painted toys, each in one form for
  near by and one for far away. `examples/playset` is a land with towns and castles of them.
- **`vista`** - `Style` gives a country a look of its own: pixels for the ground, the water and the leaves, and other trees. **`mini`** has
  painted ones, with strokes that hold from the street and from far above.
- **`relief` orb** - a land shaped by hand from above: coasts, mountains, volcanoes, forests, deserts and snow, dragged
  out on an empty sea, or a whole continent made by itself with `dreamt`. `with_relief` in `terrain` fills it in.
  `examples/continent` is one to draw, and to go down into.
- **`vista`** - `groves` gives a forest height from far above, `fine` how detailed the ground is, and `far_look` a look
  of one's own for what is far away. Shallow water is green a longer way out.
- **`seen_bent` in `render`** - what is seen from kilometres off is left out where it is not in sight, as all else is.
- **`ways` orb** - roads that find their own way between places, round hills and over rivers, and meet as roads do, and
  people who are out on them by the clock alone. `field_lines` in `plan` ploughs fields round a town, and `footing_at`
  in `terrain` says how high one stands on a bridge.
- **Zones and groups in `sound`** - a zone in the world has its own background, room and mix, with soft borders
  (`hear_zones`), and groups make way for each other, as music does for speech (`make_way`).
  `play_over` is heard from all of a place.
- **Steps, blows, scraping and rolling sound as what they are made of** - `material_of("gravel")` takes the name of a
  surface, and `footstep`, `knocked`, `dragged` and `rolling` hear both what moves and what it moves on. The new orb
  **`clatter`** does it by itself from what happens in `physics`. `examples/outing` is a path to walk through it all.
- **`tune` and `sound`** - recordings, grains, events, chance, sounds that follow other sounds, moving echoes, and parts of
  one's own in the text.
- **`settings` orb** - what a game chooses of the engine, in one text file that the build checks: its window, how loud
  each group of sounds is, which keys do what, and language. What the one who plays has changed lies on top and is kept
  by itself. `play(..., settings: made)` opens the window it asks for.
- **`set_loud` in `sound`** - music, steps and voices are turned up and down on their own. What is at 0 is not made.
- **`window_fills_screen` in `window`** - all of the screen, natively and in a page.
- **All of a figure from Blender in `glb`** - shape keys by name (`with_shape`), also in movements, pictures of bumps,
  colours painted on corners, and a colour of its own for each `actor`. Coarser versions for afar are made when the
  program starts, so hundreds can be on screen. `examples/gnomes` is a dance of gnomes, no two alike.
- **`halved` in `detail`** - half as many triangles for a mesh that bends.
- **Looks with holes** - `look(.., holes: true)` in `gpu`: pixels without colour throw no shadow and hide nothing.
- **A small game pays for a small game** - `new_render(effort: simple())` leaves out the light that bounces, glow, beams and
  more, and draws on 7.5 pictures where it was 26. `middle()`, `full()` (as before) and `by_device()` are the others, and each
  switch can be set by itself. `examples/apples` is such a game, and the speed test holds it to what it asks for now.
- **No stop when the eye is somewhere else at once, or sees farther** - the light round about is made there a few layers in each
  picture and changed when it is whole. A quick zoom over a continent drew 1,170 lists in one picture, and now 130.
- **`render` draws everything twice in each picture and not three times**: how far away it all is comes from the picture
  itself, unless something bends in another way in its shadow than where it is seen.
- **Trees in `tree` cost less than half of what they did** and look the same: nobody can follow one leaf among thousands, so
  they are put together sooner, and far away a tree keeps its whole trunk.
- **Stone that is taken hold of** - in the editor a press on a terrace, a ramp or an arch picks it, with its size and door as values, and pulling at it
  makes only that one anew. Kits say with `takes_room` where the things they draw are.
- **`turf` orb** - grass by the million blades. Only the ground lies in memory: the graphics card makes each blade where it
  is drawn, and far away fewer and wider ones. `examples/meadow` is a square kilometre with more than sixty million.
- **`near_and_far` in `render`** - a list for what is close by and a simpler one for what is far. The light between things
  and the shadows take the form that is as fine as they are, also of `coarser`: a forest seen from above draws a fifth of the
  triangles in its shadows.
- **A small thing in a `mixed` list is left out as a small thing**, and not as large as the largest in the list: a town in
  the continent sends a quarter fewer corners to the picture and the shadows, and two fifths fewer to the light.
  `Render.settles` chooses whether what is nearest is found before anything is lit.
- **Light from thing to thing in `render` asks one pixel in four in each picture**, another of them each time, and
  gathers the rest from the pictures before. A mirror in water shows thin trees whole, and what is thinner than a pixel
  no longer flickers.
- **`kits/` beside `orbs/`** - for what a game may choose and the engine should not carry: `use` finds it there as it
  finds an orb, but a kit never comes by itself, and an orb with the same name goes first.
- **`flat` orb** - games in the plane: a hundred thousand moving pictures in one draw, animated by the card, maps of
  tiles with sixteen drawings for all their edges, layers, mist, and an eye that follows. Pictures are written as text,
  painted by a function or read from files. `examples/lantern` is a wood with a cave under it to dig in.
- **`shine` orb** - light in the plane by Holographic Radiance Cascades: whatever is drawn can glow, throw soft
  shadows and pass light on, for the same price however many lamps there are.
- **`tiles` orb** - maps of tiles as text, ground for `physics` that one can dig in, and somebody who runs and jumps.
- **`sound` hears walls and rooms** - `hear_walls` lets a stone wall dull what is behind it, a door let it through, a
  hall ring as it is built and a cliff answer. What rushes past changes pitch by itself. Making the sound costs a
  third less than before. `examples/listen` is a house to walk through with the ears.
- **`ogg` orb** - the sound in an .ogg file (Vorbis), and `recording_in` takes one like a .wav. Long ones stay squeezed
  and are unpacked as they are heard.
- **`trail` orb** - what fast things leave behind them: light along a sword, smoke after a rocket, and air that
  bends what is seen through it. A stroke of four pictures is still an arc.
- **`glass` orb** - glass that bends what is behind it, clear, coloured or frosted, in panes, blocks, balls and
  bottles. `render` has `through` and `seen_through` for looks of one's own, and a game without glass pays nothing.
- **`cut_model` in `patchwork`** - one large mesh, as the ground of a game, of which the card draws only the pieces that
  are seen by the eye and by the sun. It costs nothing at the start.
- **`render` gathers a finer picture out of few pixels.** Where fewer are drawn than the window has,
  each picture is moved a part of a pixel, and what those before saw is held where it still fits.
- **`--times`** - what each picture's time goes to, by orb and function in the program and by shader on the card:
  `orbit run --times` keeps it as text, and the meter of a page built with `orbit web --times` shows it with a strip of
  the last pictures. A press on one of them tells of that picture.
- **`examples/stress`** - how much the engine manages in sixty pictures a second: one thing at a
  time is turned up, stones, blocks, grass, trees, people, falling bodies, water and lamps, until
  pictures come late, and the page tells how many it was and whether the program or the card
  held it back. `tools/speed_test.sh` counts a small scene of each.
- **`flesh` orb and `stallion` kit** - muscles under the skin, that swell and slide as the body moves and tremble when a hoof
  lands, for a few hundred numbers a step. `stallion` is a horse of 41 muscles a side that walks, trots, canters and gallops, and
  `examples/sinews` has a window to move over it. `tools/horse` makes it from its bones and muscles.
- **The picture in `settings`** - the file names a level, `simple`, `middle`, `full` or `by_device`, and turns single parts on or
  off; `render_by` begins with it and `set_render` changes it while the game goes on. `examples/hall` has a menu for it.
- **Clouds, dusk and night on the island** - `examples/island` has the sky of `heaven`, made by its weather, and three
  times of day in the menu. The lanterns of the village and the town are lit from dusk on.
- **The island's houses, walls and cave are heard** - `hear_walls` asks its bodies, so a house dulls what is behind it
  and the cave rings by its own size.
- **`sea` orb** - a sea that rolls: swell, waves by the wind, surf that comes in to the shore, foam and the look under
  water. The picture and the physics count the same waves, so boats and boxes rock in what one sees. It looks real or painted
  (`painted_water`), and `vista` and `mini` have it. `examples/billows` is an island to swim, dive and sail round.
- **`hero` swims and dives** - up with jump, down with grab, and out of the water on a beach, a quay or a boat. `water_at`
  in `adventure` tells it how high the water stands.
- **`orbit package android`** - a game as an .apk that a phone installs: native code on all cores, Vulkan, fingers and
  pads. Written and signed by `orbit` itself; Google's NDK is needed to compile the C, and nothing of Java.
- **`meter` orb** and `speed` in `gpu` - how fast a game goes in a window or an app, and which passes the card works the
  longest with: the same as the meter of a page.
- **`continent`** has buttons of its own in a window and as an app.
- **`playset` orb** - houses, town walls, castles, mills, trees, wagons and folk that look like painted toys, each in one form for
  near by and one for far away. `examples/playset` is a land with towns and castles of them.
- **`render` lights a place with hundreds of lamps**, and the sixteen that matter most throw soft shadows,
  eight on a telephone. Each place asks only the lamps that reach it. `Render.beams` has spotlights (`spot`) and
  surfaces that shine (`shining_panel`), `shaded_lamps` says how many may throw shadows, and the new orb `lamps`
  has the division of the land that does it. A look of your own takes `lamp_shade: Picture` before `open`, and
  `Air.lamp_count` is gone. `examples/lanterns` is a town with over four hundred lamps.
- **`Copies.within`** - a list of things may say where all of it is, and is left out of each picture where nobody
  sees it. The ground of `country` does: a town on a telephone went from 450 drawings a picture to 160.
- **Who is steered moves as real people do** - `mimic` brings six minutes of recordings (`people_habits`, Carnegie Mellon University),
  and `adventure` uses them for standing, walking, running, starts, stops and turns, with weight and feet that stand.
- **They kneel, sit, talk, greet, drink and sell when told** - `act` in `adventure`, 19 recordings in `mimic`. `act_at`
  sits down on the very seat one points at.
- **Jumps and landings are recordings** - two feet up from standing, a long step out of a run, and down into the knees.
- **`ride` puts a rider on any horse** - up by the mane and the stirrup, and a seat for walk, trot, canter and gallop:
  `gets_on`, `rides_on`, `gets_off`.
- **A speed test in the gates** - `tools/speed_test.sh` plays some example games as on a telephone and counts what each
  picture asks of the graphics card. Clearly more than before is red. `node tools/speed.js game.wasm` tells it of any page.
- **`actor` in `kits/`** - a man made by hand for film: Einar, by Blender Studio (CC-BY). Skin with pores and wrinkles that
  come with each muscle, wet eyes, 48,000 hairs that glide between the pixels, a hat of wool, and whole faces for what he
  feels. `examples/einar` stands him in the light of a night film.
- **`einar` in `kits/`** - the rest of him, on the bones of `mannequin`: a worn jacket, a sweater, trousers, boots, a bag and
  an arm of iron. In `examples/man` one turns him, comes close and steers him.
- **`read_along` in `voice`** - the mouth for a recording when it is known where its words are.
- **People in `face` are pleasant to look at** - open eyes, brows and lashes that are seen from afar, milder faces, short
  hair that lies close, and beards that thin out towards the cheeks.
- **`face` moves as a real person did** - recordings of somebody who spoke glad, sad, angry and amazed give life to the
  brows, eyes and cheeks, and `act_out` plays them on the whole face.
- **`render` has an eye that gets used to the light**, slowly in the dark and fast in the light,
  and **each place its own colours** that mix as one goes between them. Both can be seen in the
  cave of `examples/island`.
- **`clothes` orb** - people in a sweatshirt, jeans and trainers, on the bones of `mannequin`. The cloth was sewn wide and
  fell into folds, its threads go with the garment, and the hands have nails. `wearing` gives it any colours, and a head
  of `folk` made with `open: true` goes down in the collar. `examples/bodies` has people or mannequins.
- **People stand upright in `motion`** - with straight knees, the head over the shoulders and arms that hang, where they
  stood ready for a fight. Who runs leans less.
- **`clothes` in `kits/`** - people in jeans and trainers with a sweatshirt, a T-shirt or a jacket, on the bones of `mannequin`.
  They are built as people and not as heroes. The cloth was sewn wide and fell into folds, its threads go with the garment,
  and the hands have nails. `dressed_in` gives it any colours, and a head of `folk` made with `open: true` goes down in the
  collar. `examples/bodies` has people or mannequins.
- **Hairlines in `face` are arches** - and whole locks of hair are lighter or darker, not one strand beside another.
- **Faces in `face` move more like people** - a feeling comes to the brows before the mouth and to one half of the
  face before the other, a blink takes the cheek along, and a face does small things by itself.
- **`heaven` orb** - a sky: air that scatters the light, so that dusk is red and noon is blue by
  itself, clouds with volume that go with the wind, shade the land and stand in the water, beams
  of sun between them, moon and stars. The weather of `scenery` makes the clouds of it, and the
  country without an end has it too. `examples/clouds` is islands in the sea to pull at it from.
- **Skin from photographs in `face`** - colour, pores and folds that were there, for young and old, and `drawn_down`:
  the fine hair along a hairline, that one sees through. Brows and lashes are as thin as they are.
- **People in `motion` and `hero` move as if drawn by hand**, because they are: moves by Quaternius
  (CC0) hold the body while standing, walking, running, jumping, landing, climbing and carrying, and
  the feet still stand where they are put. Every game gets it without a change.
- **`clay` orb** - rock to shape by hand: pull it out, dig in it, smooth it, let a cliff loose in the air. Overhangs
  and arches, only what is touched is made again, and the strokes are all there is to save. `examples/cliff`
  is cliffs among the clouds, where a ring on top becomes a castle that stays when the rock is changed.
- **`castle_lines`, `castle_rules` and `plain_castle_rules` in `plan`** - a ring becomes a castle: a wall with towers and a gate, a keep with
  turrets, and houses, where there is ground to stand on.
- **`look_around` in `fracture`** - a game that waits behind a menu finds out meanwhile what holds
  up what in its buildings.
- **`terrain`** - a place asks only about the roads, rivers and shores that lie near it, and the
  ground is the same to the last bit. `examples/island` is laid out in 0.6 s instead of 1.6.
- **`mixed` in `render`** - many models as one, so that things of all kinds lie in one list. The
  country without an end asks the card for 145 works and 89 drawings a picture instead of 534
  and 350, and draws no village behind the eye.
- **`patchwork` orb** - many meshes that are not alike, drawn as one: the squares of the ground,
  the sea, the walls of a cave. The card still finds out piece by piece what is seen.
  `examples/island` asks the card for some hundreds of things in a picture, not two thousand.
- **`water` that lies still costs nothing**, and slow water is counted more seldom.
- **`cloth`** asks for the ground once for what hangs high up, and **`weather`** counts dry
  ground four steps at a time: a flag in the wind and a clear day cost half of what they did.
- **Building in a running game no longer makes it stop.** A new wall across a town took up to a
  quarter of a second in one step. `rebuild_some` in `rules` builds a few lines at a time,
  `put_up` in `fracture` leaves it to the steps after it to find out what holds on to what, and
  `beside_some` in `physics` answers for some of the pieces. `get_ready` does all of it at once,
  while a level is loaded.
- **Your first game**, a guide in Swedish (`docs/FIRST_GAME.sv.md`): from an empty folder to a
  small town at dusk, a figure to steer, a lantern from Blender, a sound, saving and a finished
  file, in 140 lines. The game after every step is compiled by `tools/first_game_test.sh`.
- **`examples/island`** - everything at once on one island: a village by a river under a dam, a
  walled town, woods and a cave, all from a few lines. One steers a figure with bombs and a
  bucket; those who live there put out fires, run from the flood and know who did it. There
  are flags in the wind, music that follows the danger, weather, and it can be saved.
- **A saved game larger than a megabyte** is kept in a page too, in the browser's database.
- **`roam` and `vista` orbs** - worlds far larger than memory without a loading screen: what
  is near is made while one walks, within the milliseconds it is given, and what one leaves
  gives its place to what comes. Large things are made piece by piece over several pictures.
  One sees twelve kilometres. `examples/journey` is a country
  without an end to walk, fly and travel through, with a map.
- **`write_data` in `gpu`** changes a part of a list on the card without sending the rest.
- **`terrain`** has `Nature.broad` for mountains far apart, `plants_on` for what grows on a
  square, `trees_over` for the colour of woods from far away, and tiles without plants.
- **`adventure` orb** - one figure to steer among solid things, with a camera, ready made: a
  game to walk around in is three calls, and all of `hero`, `steer`, `camera` and `physics`
  lies open in it.
- **`inspect` orb** - look inside a game while it runs. F1 shows the things of its scene as a tree
  with their values; a thing pressed in the picture is found in the tree, it is pulled about with
  arrows, and a value is dragged or written and seen at once. All of it lands in the scene's
  file. `play_open` in place of `play` is all it takes. `examples/inspect` is a cove to try it on.
- **`orbit ask undo`**, and `change_thing`, `undo_change` and `values_of` in `bridge`.
- **`amount` in `ui`** - a number to drag sideways or write, and `show_row` for a long list.
- **`weather`, `scenery` and `thunder` orbs** - weather that changes the world. Rain, snow, wind,
  thunder and mist follow from the air by themselves; the ground gets wet, snow settles and
  keeps footprints, lightning strikes what is tallest, and grass fire runs with the wind until
  it rains. `weather` counts, the same on every machine; `scenery` shows it and `thunder` is
  what one hears. `examples/skies` is a farm to try it on.
- **`ride` orb** - a horse and somebody on it. The horse walks, trots, canters and gallops over
  uneven ground, jumps what it dares, goes round posts and stops short at the rest; the rider gets
  on and off, sways with it and is thrown. `motion` has the `horse` and its gaits, a `Hero` can
  ride, and `examples/saddle` is a painted horse in the snow.
- **A finished game with one command.** `orbit package boat.or` makes a program for Windows
  (from Linux too), one page with all of it inside that a phone can keep as an app, and a
  program for the system it runs on: with an icon, the files the game reads, and a box that
  says why if it stops. The new `ship` orb writes the files.
- **`save` orb** - `save_game("Island/evening", game)` keeps the whole game, in a file or in the
  browser, and `load_game` opens it in later versions too: fields are found by name, and what is
  new is told rather than guessed.
- **`ui` orb** - menus, buttons, sliders, fields and what stands on the screen in a game,
  for mouse, finger, keys and pads. What the person did comes back as the program's own
  words, letters are sharp at every size, and an AI can read and press it all as text.
  `examples/menu` is a lighthouse with the menus of a whole game.
- **`ui` for games with much to keep in order**: things dragged between places, windows one
  moves, tabs, small menus on the right button, lists of ten thousand rows, maps to press on, a
  rectangle over the units, and text that is marked, copied and pasted. `examples/harbours` is
  a small strategy game with all of it.
- **The clipboard and a telephone's keyboard in `window`**: `copy_text`, the events `paste` and
  `command`, and `text_field_at`.
- **A pad's buttons are keys in `window`**: `held(s, "south")`, in pages and on Windows.
- **`folk` orb** - whole people: a living head of `face` on a body of `mannequin`, with a collar between them.
  `new_head(.., tucked: true)` and `Stand.collar` are what it stands on, and `examples/bodies` shows it.
- **`mannequin` orb** - the figure that everybody in a game can be: a body with panels, joints that
  bend and a mask for a face, in three builds, instead of the wooden eggs. It takes every pose of
  `motion`, and `adventure` draws its figures so. `examples/bodies` is a yard to try them in.
- **`mimic` orb** - figures move as somebody did in a recording: many times a second each finds the
  moment that fits best where it is going, and goes over to it without a jump, with the feet
  still where they stand. `mime_take` does one recording to its end. `examples/mimes` has five
  minutes of people from Carnegie Mellon University's collection, and takes files of one's own.
- **`bvh` orb** - reads `.bvh`, the files that recorded movements are often given away in.
- **`add_movement` in `glb`** - a movement from stances that a program has made.
- **`examples/models`** - a stage where one's own models and sounds stand and move: a `.glb` or
  `.wav` is dropped in the page, or given to the program when it is run.
- **`puppet` orb** - recorded movements on the figures of `motion`, and the rules of `motion` on
  models from Blender. Finds hips, back, arms and legs in a model by itself.
- **`model_in` in `glb`, `recording_in` in `sound`** - a model or a sound from a packed file in
  one line. A file that is wrong is told in the log, and is not seen or heard.
- **`glb` orb** - models from Blender and other programs, with their pictures, bones and
  movements: thousands that stand still, or each in a stance of its own, bent by the card.
- **Recorded sounds in `sound`** - `read_wav` makes a .wav file a sound as all others, in
  stereo, once or going round, at any speed.
- **`jpg` orb, and `read_png` in `png`** - read the pictures that others have made.
- **`json_tree` in `json`** - reads JSON and keeps numbers with decimals.
- **`ability` orb** - abilities and effects as rules in a text: what burns, spreads, is put out,
  jumps, heals and stuns, for as many as there are. Rules meet by marks, the game can ask why
  something happened, and the rules can change while it runs. `examples/magic` is a glade to
  try them in.
- **`path` orb** - who is to go somewhere finds the way, over anything that stands in
  `physics`, and finds another when a wall falls or is built. Many at once keep out of each
  other's way. `examples/seekers` is a village to blow holes in and see them come through.
- **`tester` orb** - plays a game by itself, thousands of worlds without a picture: say what
  should hold, and it tells whether it does, the shortest way to make it go wrong, how many
  the bridge holds, how one gets to the flag and where one gets stuck. The same every time.
  `examples/playtest` tests a bridge with people on it, and a board one can draw in.
- **`tester`: several futures, and goals that are guarded.** `futures` goes on from the same
  moment in many ways and `best_future` chooses, which is a player that needs no training.
  `keep_watch` plays beside the running game and tells when a change breaks a goal, or mends
  it. `examples/futures` is a rocket that lands so, with three goals to try to break.
- **`players` orb** - several players in the same world. Only what the hands do is sent; what
  one does is seen at once, and time is turned back where a guess about the others was
  wrong. Works over a net that is late and loses things, and one can come and go at any time.
  `examples/marbles` is a game to try it on, in windows and pages at once.
- **`wire` orb** - short letters between a host and those who come to it, over UDP and, for web
  pages, a WebSocket at the same port, where the page itself is had too.
- **`orbit run` follows the code.** Change a game while it runs and save: the new version takes
  over with the same step, the same places and the same window. A fault in the code leaves
  the game as it was, and a changed type keeps what it can. It works for programs with a
  bridge or a window.
- **The first `orbit run` of a game is quick.** A program with a bridge starts as soon as it
  can run, and the version that clang has made fast takes over when it is ready.
- **`orbit run --page`** - the same in a web page: new code, changed files and `orbit ask`
  reach the game in the browser while it runs.
- **`play` orb** - a whole game in one call: window, scene, sixty steps a second, and all of
  the above. `examples/play` is a small one.
- **`throng` orb** - thousands of people at once: they walk to where they are going round
  whatever stands there, keep apart, flee, and scare each other. Those close to the eye are
  whole figures of `motion`, and the others are drawn by the card from recordings of the same.
  `examples/market` is a square full of them, in a window and in a page.
- **`render`: looks with corners of their own throw shadows** - `own_form` and `own_depth`.
- **`brain` orb** - small neural nets for many figures at once, that learn while the game runs:
  from what comes of what they do, from praise, from being shown, and from one generation to
  the next. They learn the same to the last bit in a page, and are kept as text.
  `examples/puppies` shows the inside of a puppy's head while it learns.
- **`mind` orb** - figures that see and hear, remember who did what, tell each other, and work
  out from the rules of `ability` what would help: fire is put out with water from the well
  because the rules say so. They share the work, hand on buckets, and can say why they do
  what they do. `examples/neighbours` is a village to light and see.
- **`film` orb** - scenes on a timeline, written as text: who stands where, what is said,
  heard, lit and seen. They go over into play and back, choices turn the story, and time can
  be dragged and the text changed while it is shown. `examples/stranded` is a film to play.
- **`camera` orb** - eyes for games and films: through somebody's eyes, from behind without
  ending up in a wall, from above, and cameras that are told as in a film (close-up, over
  the shoulder, on a rail) and choose for themselves which one sees the hero best. A phone
  can be the camera. In `render` an eye can lean and be out of focus. `examples/cabin` has
  them all.
- **`hero` orb** - a figure that somebody steers: it walks, runs, jumps, climbs walls, comes up
  over edges, rides lifts, and lifts, carries and throws what is loose. `examples/tower` is a
  ruin to try it in, from behind or through its eyes.
- **`steer` orb** - keys, mouse, pad and fingers as one: where to go, how to look, and which
  actions are wanted, with a thumb stick and round buttons for a telephone.
- **`window` tells more**: how far the sticks of a pad are pushed, several fingers at once,
  and with `window_keep_mouse` how the mouse was moved while it is hidden.
- **`water` orb** - water that runs over the ground, presses on walls, carries what floats and
  tears down what does not hold, the same on every machine and in a page. `examples/dam` is a
  lake above a village, and a dam to break.
- **`press` in `fracture`** - a push from the side on what stands, from water or wind: a wall
  holds as long as it is thick enough.
- **`plan` and `cave` orbs** - one line becomes a whole town, a forest or a cave: a ring is a
  walled town with gates, streets and a square, a line a village, and a line on a hillside
  a cave to walk into. `examples/realm` is a country to draw them on.
- **`sketch` orb** - a place as a short text of named things: a village by the lake, a castle on
  the mountain, a road between them. Things look for a good place and roads find their own way.
  The text also says what is to be true, that one can walk there or see it, and that is tried
  on what was built. `examples/told` builds it while it is written, by you or by Claude.
- **`country` orb** - the ground, rivers, towns, forests and caves of a `plan`, made near the eye
  and drawn, in a few calls. `examples/realm` is built on it.
- **`"sea"` in `terrain`** - a coast with sea beyond it out of sight.
- **`rebuild_near` in `rules`** - what is near is built stone by stone and the rest plainly,
  so that a whole town can be followed while it is drawn.
- **`face` orb** - faces that look at things, blink, feel six feelings and any mix of them, and speak.
  Everybody is made up from a seed, as a mix of the ways heads differ (from ICT-FaceKit, MIT), with
  49 muscles, teeth, lashes, brows, beards and six ways to cut the hair, still or to pull and blow in. A line in a `film` or a number from `mind` says what
  they feel. `examples/faces` has one to talk to and two who quarrel.
- **`voice` orb** - written words read aloud in Swedish or English by a voice that is worked out, and how
  the mouth stands meanwhile, for that or for any sound file.
- **`sculpt` orb** - lumps that melt together to a smooth mesh.
- **`hair` orb** - hair, manes and fur of tens of thousands of strands, straight or curly, that hang,
  blow, follow the head and can be pulled, and look right against the light. `render` has
  `skin_look`: skin that light goes a little way into, so that an ear glows. `examples/mane` is a
  face and a highland cow in the evening sun.
- **`cloth` orb** - flags, sails, cloaks and curtains that hang, blow in gusts, drape over what
  is in the way, go along with what they are fastened to, tear when pulled too hard and can be
  cut in two. A sail says how hard the wind takes in it. `examples/windy` is a shore with all
  of them to pull and cut in.
- **`soft` orb** - what gives when it is hit: jelly that wobbles, balls that flatten and jump,
  tin that keeps its dent, a shell round a car that crumples, and mud that takes a mark. They
  lie on each other, carry crates and push back at the bodies of `physics`.
  `examples/dents` is a yard full of them with a car to crash.
- **`vfx` orb** - fire, smoke, dust, sparks and water by the thousand on the graphics card, in
  air that goes round what stands there. Effects of your own are functions in Orion.
  `examples/blaze` is a village to light, put out and blow up. Smoke and fire are in the mist of
  `render`, and `blown` lets blasts and heat make holes in it.
- **`tune` orb** - sounds and music as a text of parts, that a person or an AI writes and
  changes while it is heard: voices with notes, scales and chords, sounds for what happens,
  and dials that the game turns. What is wrong is told with line and place, and the music
  goes on. `examples/tunes` is a camp at night to try it in.
- **Notes in `sound`** - `counted`, `pitch_in`, `plucked`, `held_notes` and `each_beats` keep
  time to the sample, `string_by` is a string, `sides` a sound for each ear, `swap_sound`
  puts one sound in the place of another without a click, and `play_on_beat` waits for the
  music.
- **`motion` orb** - people and animals with a skeleton that move by rules and not by
  recordings: they walk, run, turn and stop with feet that never slide, follow slopes and
  stairs, stagger when pushed, fall when hit and get up again. `examples/figures` is a
  glade full of them to lead about and throw balls at.
- **`render` orb** - 3D on the graphics card: models by the thousand, sun, sky and moon
  through the day, soft shadows, lamps, materials, and looks of your own in Orion.
  `examples/town` is drawn with it, in a window and in a page, and has day and night.
- **`bridge` orb and `orbit ask`** - change a scene's file and the running game follows,
  save what was moved in the game back to the file, and ask or change a running program from
  a terminal: `orbit ask see gull`, `orbit ask back 60`. It is linked in while a program is
  being worked on (`orbit run`, or `--live` to `build` and `web`), and never in one that is
  handed over. `examples/bridge` shows it.
- **`orbit ask picture`** - what the running game shows, as a file in `build/pictures`, so an
  AI can look at what it changed. The game gives it with `picture_asked` and `give_picture`.
- **`png` orb** - writes a picture as a PNG file.
- **Shaders in Orion.** `shader_of(f)` turns an ordinary function into a shader for the
  graphics card, and refuses what a card cannot do when the program is built.
- **`gpu` and `shader` orbs** - drawing and counting on the graphics card with those
  shaders: Vulkan on Windows and Linux, Metal on Mac, WebGPU in a page.
- **`window` works everywhere**: Windows, Linux, Mac and pages, with keys, mouse and text.
  The old one, for Windows and its pixel buffer, is gone.
- **`examples/lights`** - 200,000 lights that the card moves and that follow the mouse.
- **`physics` orb** - balls, capsules, boxes and hulls that fall, meet, stack and come to
  rest, in 2D and 3D: pushes, lifts, ghosts, rays, and fast bodies that stop at walls. The
  same steps give the same answer on one core, on all of them and on the web, so a game
  can be taken back in time. `examples/castle` is a castle of loose bricks to try it on.
- **Joints, ground and bodies of several shapes in `physics`**: `pin`, `hinge`, `slide`, `weld`,
  `wheel`, `rope`, `rod` and `spring`, with ends, motors, springs and a force they break at;
  `hills` and `land` for ground of triangles; `made_of` for one body of many shapes.
  `examples/drive` is a car with a trailer to drive over hills and a hanging bridge.
- **`terrain` orb** - ground and biomes without end, made from a number and the lines drawn
  on it: rivers that run downhill, ridges, lakes, shores, and roads that cross water on
  bridges. Only what is near is made, finely by the eye and coarsely far away, and it is the
  same on every machine. `examples/wilds` is a country to draw on.
- **`fracture` orb** - walls, houses and anything of many blocks that break where they are
  hit and fall when they have lost what carried them, the same way every time. What stands
  costs next to nothing. `examples/ruins` is a town to tear down, with time to turn back.
- **`standing`, `pull_out` and `beside` in `physics`**: one body of thousands of pieces that
  can be taken out of it. A `ray` says which piece it found.
- **Data as Orion text**: `embed "island.scene" as Scene<Parts>` reads a file, checks it
  against the type and packs it to binary while the program is built; a wrong field or
  value is an error with the file and the line. `text as result T` does the same while the
  program runs, and says what is wrong instead of stopping. A file holds only data (`config` orb).
- **`scene` orb** - things made of parts and from templates, put in a `world`, and changed
  there while the program runs. `examples/scene` shows it.
- **`assets` orb** - files read in the background, in a page too.
- **`rules` orb** - draw a line and rules build the rest: walls with towers and gates,
  houses with wings, windows and roofs, roads. Only what is near a change is built again,
  so it can follow a finger, and a rule of your own is a function from a part to parts.
- **`shape` orb** - splines, outlines and meshes: tidy a drawn line, walk along it, fill,
  raise or sweep.
- **`examples/town`** - an island to draw a village on, in a page, with time to turn back.
- **`world` orb** - many objects at once (ECS): ids that never mean another object,
  a packed column for each kind of data, and systems that run on all cores with the
  same answer every time. An object can be under another, as a wall under its house: it
  goes where the house goes, and is removed with it. The orb takes the place of `store` and `timer`, which are gone.
- **`math` has vectors, turns and matrices**: `Vec2`, `Vec3`, `Vec4`, `Quat` and `Mat4`
  in `f32`. `ori` uses them; its own `V3` is gone.
- **`examples/swarm`** - 100,000 moving objects, on its own and in a page, with the same
  answer in both.
- **`p.xs[i] = v` and `f(edit p.xs)`** change a list in a field where it stands, and
  `edit` parameters no longer copy the list they are given.
- **Small functions over records of numbers cost nothing**: they are put where they
  are called, and no record in between is made (`orbs/orion_inline`).
- **`continue` in a parallel loop.** The turns are handed out in stretches, so a turn
  can be as small as one addition. `break` is refused.
- **`f32` is 32 bits**, reckoned, compared and written as such. `number` is as it was.
- **Lists of records of numbers lie packed**, laid out as in C, so they can be handed to
  a graphics card as they are (`orbs/orion_pack`).
- **Loops over lists of numbers run several items at a time**, after asking once that
  every list is long enough (`orbs/orion_lanes`).
- **Find all references and rename** in the language server, across files and in
  the holes of a text. A rename that is not sure to be right is refused with the
  reason.
- **`whisper` orb** - speech to text over the vendored whisper.cpp 1.9.2, four
  calls, wav in. Takes exactly what `mic_take_wav` writes.
- **`mic` orb** - capture on its own thread into a 30-second ring, downmixed and
  decimated on the way in. Headless builds link a null backend and still run the
  whole path.
- **`sqlite` orb** - a real SQL database in one file, no server. Bound `?` params
  are the injection-safe path, proven by a hostile string in the gate.
- **Width-exact sized-integer arithmetic on both backends.** `x: u8 = 200` then
  `x + 100` is 44 natively too (it used to answer 300). This was the last known
  correctness gap between the two backends.
- **The general-software floor** - `env`, `interrupted()`, `secure_bytes`, a
  `time` orb, an `http` orb, and `link = "vendor/x.c"` in Orbit.toml for
  vendored C.
- **Debugger v1** - `orbit debug prog.or` keeps a call trail (last 64 entries)
  and prints it newest-first on a crash, a trap, or a `breakpoint()`.
  Instrumentation is opt-in; a plain build pays nothing.
- **A file watcher** - `orbwatch` reruns a command on change and kills the stale
  run. Drove out `modified_at` in `os` and `int_from_text` in `text`.
- **Child processes the scheduler can wait on** - `start_command`,
  `finished_within`, `command_result`, `stop_command`, `cpu_count()`. The test
  runner uses them: the suite went from ~79 s serial to ~17 s wall.
- **Traits as explicit dictionaries.** `o.method(args)` calls the fn-typed field
  `method` on the struct value. No implicit resolution: you can see which
  dictionary is passed.
- **WebAssembly** - `orbit web prog.or` builds a module for a web page. The host
  supplies capabilities through imports; Orion owns its memory. The async
  scheduler stays native.
- **A WebAssembly conformance gate** - every smoke test run through wasm in node
  and compared to the native answer. Wired into CI as a regression ratchet.
- **The Field Guide playground** - a Run button on every sample, compiled to
  wasm in place. A construct wasm cannot lower says "native only".
- **A library reference page** (`docs/reference.html`), generated from `orbs/`
  so it cannot drift. `docs_check.sh` fails if the committed page is stale.
- **Which lines no test runs** - `bash tools/covers.sh` runs the tests with a compiler that tells of each line it comes to,
  and `orbit run tools/covers_view.or` shows what is left, for the compiler, the library and every orb. Any program does the
  same with `ORION_COVERS=<file>` when it is built and run. What only a shader comes to is counted by itself.
- **What reads a file is given it broken** - `tools/readers_test.sh` hurts talks, quests, rules, films, tunes, models, pictures and
  sounds in a thousand ways each, and nothing may stop the program or go on for ever.
- **Orion Showcase is components and systems** - its fifty stands stand in their scenes with what they do, as `plays = tower`, and each
  part of it is a line of `use` that can be taken away. The program does a third of the work it did for a picture.
- **A scene can stand in a scene** - `scene = "cave"` on a thing, and lamps, sounds, colours and the eye come from systems.
- **Pictures without a window** - `orbit run -- still 1280 720 out_`, from the places a game names in `stops()`.
- **`orbit test` runs a game that has no `main`** - with the tests in all of its files.
- **The guide's game is forty lines** - `docs/FIRST_GAME.sv.md` has things, components and systems, and no `main`. Ten coins and the Greenhouse are made so too.
- **What a scene says is there by a line of `use`** - `town` builds the lines and makes them firm to walk against,
  `nursery` puts its tool in the editor. `kept_as`, `ways_to_begin`, `loading_screen`, `editor_tools` and `kept_changes` say the rest, and systems change `sky` and `plant`.
- **A list in a `use` may name a value**, as `use flora (plant_names)`.
- **A game has no `main`** - it is `component`, `event`, `singleton` and `system`, and `use engine` starts it. A thing in a scene has its
  components written straight on it, a file of a game is taken away with its line of `use`, and an orb can bring systems of its own
  (`systems.or`). The templates are written so, and `orbit new mygame windowless` is a program without a window.
- **`see` tells what a thing has now** - `orbit ask see hero`, and `see` in `orbit mcp`, give the place where the game has put it and its
  components as they are, in a game without `main`. Before they only told what the scene says.
- **A land of your own is firm** - `walk_on(high_at)` in `adventure`, where `high_at` says how high the land is in a place, and one walks on it
  however large it is. Who has got under it is put on it again.
- **Claude and other AI tools work in the running game** - `orbit mcp` speaks the Model Context Protocol, so a tool that knows it can start a
  game, see its things and take pictures of it, change the scene, undo, stop time and turn the dials, while a person watches the window.
  `claude mcp add orion -- orbit mcp` lets Claude Code in. It goes through the same door as `orbit ask`, which a finished game does not have.
- `orbit run` says why a program with a window went away: the time, which version, what it ended with, and whether its
  window was asked to close. On Windows a new version no longer comes in front of the program one is in,
  also when its window is maximised. One that takes over while the first still loads waits hidden for its first picture,
  and gets the port that `orbit ask` and `orbit mcp` knock at as soon as it is free.
  When a graphics card is lost on Windows and the program begins anew, `orbit run` goes on with it, and its port is free.

### Changed
- **A battle by day costs the card less** - while the sun is up what has roots stands still for the shadows of fires, though the wind bends it, and one fire has its turn in each picture:
  a fifth as many triangles. What `flesh` draws and a horse's harness are no longer drawn into the blocks light bounces between, trees have a fourth form far off, and
  `without_small` in `detail` leaves out what is less than a pixel of a town.
- **`orbit run --record` says which shader took the time** - each `make a look ready` has the shader's name in it, and `wait for a look` is when the program stood still for one.
- **A large game begins sooner after it is built** - the first version that `orbit run` shows takes the parts that are built already as fast as can be, and builds in a hurry only the rest.
  Figures of `extras` are read seven times faster: their pictures are no longer copied for each row.
- **No Menu button over a game** - nothing of the engine lies over a game in play. Escape opens the menu, or Start on a pad. Whoever plays with
  fingers still has a small button.
- **120 pictures a second where the screen shows them** - `render` gives up pixels, down to two thirds each way, for as many pictures as the screen shows, `aims` (120) at most.
  It was content with 60. Where nobody knows the screen's rate, as on Linux and in a page, all is as before. `window_screen_turns()` says it.
- **A nearly empty scene costs the card less** - light that bounces is laid out a fourth as often once it has gone round and nothing changes, and a scene
  with fewer than 700,000 triangles (`Render.hides_from`) does not ask what is behind what. The stone of `terrace` is cut in pieces, so what nobody sees is left out:
  the 3D template has 135 drawings a picture where it had 235, and 58,000 triangles that nothing culls where it had 900,000. `only_cut` in `detail` cuts without
  making anything coarser, and `in_pieces` gives up on what hardly gets coarser, as loose stones, which took seconds.
- **Pixels given up for nothing come back** - a picture that is late with the fewest pixels tries, now and then, whether finer ones cost anything. Before, one made
  coarse while a land was laid out could stay so.
- **A game's tests in half the time** - `orbit test` leaves out what a game does not use of the orbs, as `orbit run` does, and is built to be made fast and not to run fast:
  407 s is 189 s for Bramblewick, with the same tests.
- **The grass of `terrace` costs less** - its blades are lit as those of a lawn and not as stone, and none lies there twice. It is most of what stands in the 3D template.
- **Fuller pieces in `detail`** - no group of pieces ends in a nearly empty one, and the last few become one: a vase far away is 1 piece where it was 11.
- **A fixed size is not dearer than the automatic one** - `fine: 1` or less asks for light in one pixel of four too; `fine: 2` still asks in all. A model in pieces may be a whole pixel off, before 0.6.
- **Against the light one still sees** - the eye that gets used to the light (`Render.pupil`) lets what is much stronger than the most of the picture, as the sky behind a
  castle, count less.
- **Lamps shine into skin** - what `lit_skin` and `skin_look` draw lets the light of lamps in as it does the sun's: the edge of a shadow on skin, wax or
  jade is soft and takes the colour of what is inside.
- **Hills of rock** - where the land of `vista` is too steep for grass it has cracks and swellings, grey here and warmer there, and no longer a pattern as in
  woven cloth. `split_rock` in `render` is the same for a look of your own.
- **Work on the card goes side by side** - a `compute` waits for those before it only when it reads what they wrote, or writes what they read. In Bramblewick more
  than half of the waits are gone. The screen tests ask Vulkan's own layer whether anything begins too early.
- **Small shine keeps still, and rough metal is as light as it is** - where the way a surface faces changes much from one pixel to the next, `lit` takes it as rougher, so
  wet stone and thin edges do not glitter as the eye moves. Light that is thrown about in the pits of a rough metal comes out again.
- **Moonlight instead of blue** - night and dusk in `heaven` and `skydial` are nearer to grey, as a night looks to the eye, also in games with the plain sky of `render`. A sunset lays less rose on what it does not reach.
- **Less to do for a picture while lighter shaders are made** - `render` looks through the text of a shader once for what a list has no use for, and not again in every picture.
- **What is the same in a whole picture is read as fast as a number in the shader** - what a shader is given as one thing and not as a list, such as the
  `Air` of `render`, now lies where a card keeps such things (a uniform buffer, on Windows, Linux, Macs and in a page). Counted for an RTX 3050 with Mesa's compiler
  the pixels of a house take 22 % less by night and 31 % less by day.
- **The light asks in an order that leaves less to keep** - the sun first, then the light round about, and the lamps last, laid on the rest; and what lies clear
  over a skin is no turn of a loop. A card like that then has room for 24 groups of pixels at once on houses and ground by night and not 16, and 28 by day and not 20.
- **Snow without puddles is lighter for the card** - what a puddle mirrors took room in every pixel of the ground as soon as snow, leaves or sand lay anywhere, also where
  no water stood. Now it is left out until some does. Counted for an RTX 3050 there is room for 20 groups of pixels at once on such ground and not 12.
- **More pixels at a time in houses and ground** - the light of `render` keeps fewer numbers for each pixel while it works, so a card has room for more of
  them at once: a quarter less at night and a sixth less by day, as Mesa counts it. The light is the same.
- **Lit windows cost less at night** - lamps that lie together get a square of cells of their own, wherever the eye is, and what a place asks
  first is read at once instead of twice. In a trial with 40 lamps 300 metres away a place asks 1.4 of them and not 15.6, with the same light.
- **Stones far off are plain boxes** - what is built with `mason` is drawn with 12 triangles a stone instead of 44 from 60 metres on, where the bevel
  is thinner than a pixel, and so are most of its shadows.
- **A room rings as a room** - an echo in `sound` is a rush after a twentieth of a second and not a row of claps, and does not ring in one tone.
- **Nothing goes over the top** - the most that is heard is a decibel under what the speakers can do, between the samples too.
- **Rain and wind are quieter** - 14 decibels in every game with weather: a storm one can talk in. Bramblewick has recorded nature and music, and Vardeld's music is played by instruments.
- **A small change of the code is in the running game sooner** - `orbit run` read the program's own files again for each file in it, and
  carried up to 200 MB of moments to go back to over to the new version. Now it reads them once, and carries 16 MB, spread over the same time.
  A changed `.ui` file is seen by itself, and on Windows the new window stands between the same others as the old one did.
- `orbit package` makes a large game on all cores, as `orbit web` does: a new project becomes a page in 58 s and not 161 (four cores), and a second time in less.
  It is as fast to play and 4 % larger to fetch.
- **Large games compile in little more than half the time** - Orion Showcase in 24 seconds instead of 41, Greenhouse in 17
  instead of 28. What comes out is the same to the byte. The compiler went through each function close to seven times to find
  where fractions are, copied every word it had read for each orb, and asked about hundreds of values for every function.
- **What has not changed is not built** - `orbit build` and `orbit run` see by the files that nothing is new. The 3D template opens in 0.06 s, not in
  24 s, and the compiler gets ready for the first change meanwhile.
- **A finished game in a fifth of the time** - `orbit package` compiles once for all systems and gives clang the parts that a build has made already:
  Linux, Windows and the web in 2 minutes and not in 9, and the game is as fast.
- **What a finished game takes along** - the sounds in `sounds` as well as the models, and never what they were made from. A `model` in a scene that is
  nowhere is told with file and line, and Windows shows the game's name, version and maker.
- **A new project is ready for git** - `orbit new` writes a `.gitignore` and a `.gitattributes`.
- **`sorted` takes only the list**, numbers or texts, smallest first. An order of one's own is `sort_by(xs, (a, b): a.far < b.far)`,
  and the type `order_of` is gone. `max_by` and `min_by` of an empty list stop the program, as `max_of` does.
- **`sound_dial`** - a value turned in a sound was called `dial`, which is now what is turned in a program.
- **How a form of its own moves, and how deep it is, `render` works out by itself**: `own_form(corners, pixels)` is enough, and
  `Copies.depth` and `Copies.went` are only for what has holes. `moves:` names what changes, `clear: true` what one sees
  through, `solid:` corners that answer a `Surface`. `gone_from` is gone, `own_going` takes the same corners as the look,
  `write_deep` takes `told`, `write_going` takes `air`. `hair_look`, `fur_look` and `new_paint` answer a `Look`.
- **Values are counted faster** - where the compiler knows that a word is an address, or 0, the running program no longer looks up what
  size of value lies there, and a number is seen to be no value without a call. A tree of small values takes a fifth less time and sorting
  a million numbers a third less.
- **Tables with numbers for keys** - a table that began as `{0: 0}` had its keys as texts, and wrote out a number for every read and write. Its keys
  are numbers now, `{-1: "a"}` is allowed, and the key asked for last is remembered as it is for texts: counting three million numbers
  goes from 0.52 to 0.11 s.
- **Loops over lists of records and rows** - a loop that reads and writes the same place each turn (`bodies[i].x`), or a row (`rows[y][x]`), asks once before
  it begins and not at each turn: planets that pull at each other go four times as fast, a grid and a product of matrices 1.4 to 1.7 times.
- **`sorted` for numbers and texts** - is done by the runtime, two to four times as fast. `any`, `all` and `find_index` stop at the first answer.
- **An error shows its line** - with a mark below the place, and says `did you mean ..?` for a function, a field, a case or a type that is nearly right. One mistake
  gives one error: `for`, `let`, `null`, `def`, `;` and `a ? b : c` are told how they are written here, and a name nobody reads is only spoken of when nothing else is
  wrong. A line further in than the one above it, and `use iter each`, were read as something else without a word; they are refused.
- **The editor mends what the compiler found** - a misspelled name, a name that must be `edit`, one nobody reads and a stray `;` have a button that puts them right.
  A call says what it takes while it is written, and which of them comes next; what stands under the pointer comes with the comment above it; a name is found in the
  whole folder. Asking about a name in an orb took three seconds and takes 0.15, all names 3 s and 0.07, each place it is used 7 s and 1.5.
- **`physics` keeps up with Rapier** in large heaps: 8,000 boxes 28 -> 10 ms a step on four cores, 8,000 balls 18 -> 6, with
  the same sums on one core, on all of them and in a page. What touches is kept from step to step, and nearly all of a step is shared.
- **Small records are given to functions and handed back without memory**, `f32` parameters stay 32 bits, and the threads of
  `loop parallel` join and leave without a lock, each with a stretch of its own.
- **`f(edit xs[i])`** changes an item of a list where it lies.
- **`p.x = v` writes in `p` itself** when nobody else has it. A record with a text, a list or another record in it was made
  anew for each field that got a value. Sound in a page takes a fifth less time, and the page of `examples/continent` is
  a seventh smaller.
- **A list of constants is made once** - `[1, 0, -1][i]`, and a list that a file names, lies in the program when it is only
  read, instead of being made anew at each use. Two whole games run 3 to 5 % faster.
- **Crowds in `extras` cost less than half on the card**: there are six finenesses, and those far off have as many triangles as
  they have pixels. `throng`, `extras` and `villagers` take a quarter less of the program's time.
- **`render` goes back when finer pixels cost the 60 pictures a second it had**, on a computer as on a telephone.
- **Towns are kits** - `rules` builds what stands along a line, and knows nothing of walls and houses. Those are in the new
  kit `town` (`draw_town`, `town_rules`, `plain_rules`), and `plan`, `sketch` and `country` lie in `kits/` too: write
  `use town`, `use plan` and so on. `land_rules` in `terrain` takes the rules it is to build on, `land_rules(land, town_rules)`,
  in place of `plain_land_rules`. A `Line` that is `stiff` is straight between its corners, and `drawn` takes the
  size of any line.
- **`Render.gathering`** set to false draws each picture by itself, without help from the pictures before.
- **`next_step` in `physics` takes all the time that has gone by**, and not one tick or two: somebody who runs no longer
  hops to and fro before an eye that follows when there are not just 60 pictures a second.
- **`render` chooses what to draw in a forest with a quarter of the work**: the card asks about 32 pieces at a time, what was seen in the
  picture before is remembered and not asked for again, and what is counted on the way is counted once for 32 words. A
  small card draws no more than one ring of the sun's shadows anew in a picture for what moves.
- **Two copies of whole lists are gone.** `edit row = rows[i]` followed by `rows[i] = []` takes the row out without
  copying it, and `loop v in s.voices` lets go of the list when the loop ends, so a write after it is made in place.
- **More loops over numbers run several items at a time**, natively and in a page: over a part of a
  list, `xs[at + i]` and `xs[row * wide + i]`, over a list in a record, `b.weights[at + i] = v`, and with
  `abs`, `min` or `clamp` in them. On one machine in the cloud 4 to 180 times faster, and a `brain` learns in a seventh of the time.
- **A game is compiled faster.** `orbit run`, `build` and `web` compile only what a program
  uses of the orbs that came with Orion, and what a number may hold is worked out by going
  again only through the functions it matters to. `orbit check` and `orbit test` still go
  through all of every orb.
- **A list that grows in an outer loop and is written in an inner one** is no longer copied
  for each turn.
- **A list that began with a `u8`**, and whose type nobody wrote, refuses a wider number; 300 went
  in as 44. `list of u8` written out goes round as before.
- **A text, a list or a record given to a parameter without a type** is refused when the program
  is built, with the type to write. Such a parameter is a number, and got an address.
- **`append` grows a list where it stands, wherever it lies**: in another list, a table, a field
  or an `edit` parameter, and also as `append(append(xs, a), b)` and `xs += [a, b]`. Whether somebody
  else has the list is asked when the program runs. 240,000 of them took 18 s and take 11 ms.
  `orbit slowfacts`, which listed those that copied, is gone.
- `ask` in `bridge` is called `ask_game`, so that it can be used beside `ask` in `ui`.
- **A step of `physics` costs a half to a quarter**, with the same answers: a bridge of 13
  planks with ten who stand on it goes from 0.49 to 0.14 ms a step, six balls that roll among
  700 resting boxes from 0.94 to 0.33 ms, 700 boxes that all move from 3.6 to 2.0 ms. Most of
  it is the compiler's, so other programs gain as well: a variable of a record of numbers is
  kept as its numbers, long functions get small ones put in place, a list that is read before
  an `if` or written in a loop is not counted for it, and a `loop parallel` with little to do
  takes its turns on one thread.
- **A list born in a loop grows where it stands**, also when the whole of it is read or kept once
  it is filled. Each `append` copied the list before.
- **A table with whole numbers for keys is found by its hash**, as one with texts is: a million
  lookups among 16,000 keys take 5 ms, and took 4 seconds. Taking a key out no longer makes the
  whole index again.
- **`orbit fmt` gives code one layout**: indents, spaces, comments and blank
  lines. It checks that the result is the same program, never moves a line break,
  and goes into subfolders. The VS Code extension formats with it too.
- **No made-up values.** `t[k]`, `get`, `get_int`, `get_map` and `get_list` stop
  the program when the key is not there (they read 0, "" or crashed); `get_or` and `has` are the way to ask.
  A text that is not a number all the way stops `as number`, `parse` and
  `parse_float`; `is_number(t)` asks first. `json_parse` stops on text that is
  not a JSON object, and the new `json_read` answers with a `result`.
  `json_whole` and the other readers stop on a value of another kind;
  `json_kind(o, key)` asks first.
- **A `fn(A, B) -> R` parameter carries its signature.** Wrong argument count is
  a compile error, each argument's shape is checked, and the declared return
  type propagates through the call. Function values are typed end to end.
- **`result` and `option` are native generic sum types**, not struct
  conventions. They cross an orb boundary, carry any payload, and propagate with
  `?`. The lying `unwrap` is gone: Orion has no panic, so it could not be written
  honestly.
- **Effects come in two tiers.** One-shot (`perform` / `handle` / `resume`) is
  the supported core. Multi-shot (`ask` / `resume_with`) is experimental and
  rides on Windows fibers.
- **A collecting `loop` takes an indented body.** The trailing expression is
  collected and `yield expr` collects more mid-body. The `where` clause is gone;
  `if ...: yield` replaces it.

### Fixed
- **A value given by name is told by its own name** - `words("x", tone: [accent])` was read as the parameter that stands where `tone` was written, in a program where some name is
  both a choice and a function.
- **The button in the corner is gone while a page has the whole screen**, and a sign over a thing hangs right in a game with a picture of its own.
- **A wood no longer has all its shadows drawn anew while one moves** - a list that `stays` is rooted whatever bends it, as wind and where one treads.
  In Darkwood the sun's shadows were drawn in all four rings in every picture on horseback.
- **A new key goes at once, everywhere** - an action that a game has in two modes, as to mount and to get off, changed in one of them only, so the menu showed the old key and
  two actions had the same. Now it changes in all of them, and the settings menu says who got the old key, which key does two things, and why nothing was changed.
- **Autumn trees and hilltops** - a red tree in the sun is red and no longer burnt out to white, a tree far away stands on its trunk, its leaves there
  are half as large for one who draws few trees leaf by leaf, and grass along the top of a hill is lit as the grass below it and not black.
- **The editor goes on where it stopped** - a hand that moved and let go in the same picture, as where a picture takes long, or Escape in the middle of a pull stopped
  the program, and so did the figure's window in a pane with no room for it. `play_test` has one who builds in the 3D template without a thought.
- **What is changed can be taken back, whatever it is** - in Changes: a component that is new is one change and not one for each of its parts, and what a game has of
  its own is changed where the scene says it, as `spins` or `own.spins`, and not beside it, where nobody read it.
- **A list that is born empty and read first** - with `edit xs = []`, and `xs` read in a loop further up than where something is put in it, numbers with fractions came out as other numbers, and
  a table in it did not link. Now what it holds is known from the start, and where it cannot be known the compiler asks for its type.
- **Wrong ways to write it that work or are told well** - `max(xs)` and `min(xs)` of a list, and `maybe of number`. A function that takes too few things is told of where it is handed over and not
  inside `sort_by`, and `Box: number, number` in a type says how one of several is written.
- **What a change left behind** - after a change `orbit check` and `orbit run` said nothing of a name that is never read, and a mistake on the line of the last one, or in a call that needed
  a new copy of a function, could make them miss the next mistake or start over. A whole number is no longer given a fraction because another loop in the function has a name like it, and
  `edit` before what is given to a function that is not there says that the function is not there.
- **The keys in the texts are the game's** - the free flight in the editor and in photo mode told of its own, and `[jump]` was left as it is written.
- **A list of constants never stops a program** - `f([3])` could end in "the program reached for memory that is not its own" in a program made with `-O1`, as `orbit run` makes a
  large game. Only a list on the heap is asked what it holds.
- **Winter holds together** - a bare wood far off has trunks and twigs and not loose triangles, the sky is as grey as the snowfall under it, the sea freezes after
  the lakes and no waves go under ice, flowers lie under the snow, and feet leave prints in snow on stones.
- **No dark bands before one who runs** - where the light from round about was not worked out yet the ground was nearly black, in bands and patches with steps.
  It is as light as under the sky there until it is known.
- **A stop on the card takes no pixels** - one picture that the card held for seconds made all the picture coarse and then fine again, seen as trees that flicker.
- **`orbit run --record` does not hang at the start on Windows** - a program that loaded a dll, as a graphics driver does, while it was looked at could stand still for ever.
- **Craggy stones are cheaper from afar** - one bad step no longer spoils the coarser models of a `fine_model`: as fair to the eye, the rocks of Bramblewick are
  1.6 million triangles in a picture and were 2.8.
- **Stone from close by looks like stone** - the grain one sees there is small pits, and no longer dark spots as on a hide.
- **Skin, mist and beams of light on a Mac** - how deep a shadow lies was read a metre wrong there, so the sun shone through a whole head and no beam was cut off by a wall. A window
  there also does what `window_does` says, and `orbit build --nsight` makes shaders that a Mac takes.
- **Programs link on a Mac, and for Android, again**: what notes who takes memory is not there, and was called all the same.
- **The first menu moves on while a program makes its shaders** - natively as in a page: the first pictures are gone through without drawing, all their shaders
  are asked for at once and made side by side, and the menu is drawn meanwhile. Before, the program stood still for one shader at a time the first time it was started.
- **What has been built is kept for three days**, as was meant: on Linux and Mac it was thrown away after four minutes, so a small change took as long as a new
  program, and two that were built at once could take a part from each other.
- **`use character` without `use adventure` builds**: a game with a plain `use physics` made the features beside it forget which `box` they had asked for by name.
- **Mirrors without steps** - what a pane or a lake mirrors from outside of the picture ends softly and slantwise, and no longer as a stair of blocks. The panes of
  Bramblewick are a little bent, as old glass is.
- **Play went back to the menu** - a game that was ready within a second and a half, as the 2D template is on a fast computer, opened its first menu again as soon as one had left it.
- **The 2D template lagged** - its wind was unpacked anew for every picture. The recordings of `wilds` and `orchestra` are now read the first time one asks and
  then kept, with `kept_recording(name, bytes)` in `sound`, and both templates are among the games whose work `speed_test` counts.
- **No dotted line where a lake meets a cliff** - foam thinner than a pixel is drawn as wide as one and as much fainter.
- A large game could not be built for the web on Windows, "The command line is too long": the parts it is linked from are named in a file.
- `orbit package linux web` made both in the same folder, and one took away what the other was making.
- `ok(x) then` in a `choose` was refused in a program that uses `net` or `file`, which have a function called `ok`.
- **A figure runs up a stair as fast as on the flat** - `hero` took the steps a little farther up for a wall, slowed down and stood there, up to
  five times slower on a steep road. Stairs drawn by hand, bridges and steep roads are now as quick up as down, at a walk and at a run.
- **A picture of layers is whole before it is read** - what drew with `layers` right after a part of it was laid in could begin too early on a fast card, and
  show what lay there before.
- **The menu can be read over a light game in the plane** - what is behind the menu and the settings goes dark there too.
- A `choose` whose arms gave a number and a text, a number out of a field handed on as a text, and `t: text = n` with a number from a function crashed the
  program while it ran. All three are refused, and say which is which. A `choose` between what another `choose` gives is built.
- The compiler looked away from what came out of a table (`ages["Bo"]` for a text), from what a function without a name answers (`f: () -> text = (): 3`), and
  from a truth or a choice where a number is wanted, and the other way round. Of 7,560 small programs with a value of the wrong kind in 12 places,
  1 in 8 got through; now 1 in 60, and nothing in the engine or its games had to change.
- A truth or a choice in arithmetic (`true + 3`, `Red * 2`, `-done`, `xs[found]`) and a text in `abs`, `min`, `max` or `clamp` are refused. They were counted with as
  whatever number they lay as. `if done then 1 else 0` counts a truth, and `Red as number` gives a choice's place.
- What is wrong in a hole, `"{hits + nme}"`, is shown where it stands and not where the text begins, and each hole of a line has its own error. So does a stop
  while the program runs.
- A number with a fraction taken out of two cases at once, `some(num(v)) then lit(v)`, was refused as a whole number, and so were `[(5, "e"), (4.5, "d")]` in a loop. A lambda whose parameter is
  `list of ..`, handed on beside text, stopped the compiler.
- One fault gives one error: what only follows from it is not said. A program with eight faults of the kind one makes coming from Python gave 16 errors, now 8, and each says how it
  is written here: `[x for x in xs]`, `xs[1:3]`, `a if b else c`, `f"{x}"`, `"%d" % x`, `[0] * n`, `while`, `edit` before a field, `round(x, 2)`, `to_lower`, `pi` without `use num`.
- `7 or 100` is refused. It gave 7, and `0 or 100` gave 100, though a 0 is not missing. `or` goes after a truth, a `maybe` or a `result`.
- A `main` that ends with `require` ends with 0, and not with the name that was given just above it.
- **Plants cost nothing while they stand still** - `garden` went through every plant of the scene, and wrote a text for each, as soon as anything at all had moved, which in a
  living scene is every picture. Now only when one of the plants has been changed: a tenth of the time in the Showcase.
- **No doorway in the Showcase stops who walks** - fire, cloth and bricks were made when somebody came near, all in one picture. They are made on another core, and one at a time.
- **Lit windows and lanterns stand still at night** - what has `shade: false` and no look of its own is drawn solid, and now counts as solid too. It was
  taken for smoke and drawn raw, so in the castle 22 of 100 pixels round the windows leapt in every picture, and now 0.04.
- **A new project gives a setup exe on Windows** - only one with its program in `src/` did, which is not how `orbit new` makes them.
- **`orbit test` in a game without tests** says so at once. It built the game and opened its window.
- **Edges have no dots when few pixels are drawn** - with a quarter of the window's pixels drawn, a pixel of the window that happened to have a drawn
  one in its middle took that one's colour whole: a dot on every roof edge, elsewhere in each picture. `gather_over` in `render` now asks more of
  what lies around, and believes one drawn pixel less the fewer there are.
- **An opening one goes out through leaves no dark lines in the sky** - `gather_over` in `render` took what was held beside an edge that had gone on for
  something thin that this picture missed, and kept it for some pictures.
- **Many joined bodies hold together** - chains, rings and welded pieces at sharp angles could take speed out of nothing and fly off at hundreds
  of metres a second. `physics` now lets go of what a joint was held with as far as the joint is unsure. Beams sag no more than before, at the same speed.
- **A save that is hurt costs one save, not the game** - the one before the last is kept beside it, `load_game` opens that when the last cannot be read,
  and `opened_older` says so. `save_soon` leaves the wait for the disk to another thread: 0 ms in place of 61 on a slow disk.
- **Saving by itself does not hold up the picture** - `engine` saves with `save_soon`, also when the window is closed or somebody goes to another program.
  When it cannot be saved the menu says so.
- **A slow computer shows more pictures** - a game whose steps take longer than the time they cover takes fewer of them for each picture: 17 pictures
  a second in place of 7 with steps of 25 ms, and the game goes as fast as before.
- **What goes its way is even after hours** - lifts and platforms lost whole seconds in a long game, and went in jerks. The clock in `Things` is a `number`.
- **A thing beyond all bounds does not stop a game** - a slip in a scene, as `1e24` for a place, did.
- **Large scene files are read almost twice as fast** - ten thousand things in 150 ms in place of 270, and `config_lines` in 80 in place of 1,800.
- **Sound in places costs a third** - water, wind and birds (`bed` in `ambience`) are made once on another core and played again and again, and the eight
  strongest are heard at a time. Bramblewick had 31 at once, and they were more work than all else in the picture.
- **Who plays from far away gets to play** - in `players` a guest more than about half a second from the host looked on and was never heard, and one whose
  net was cut just as it came in was left outside for good. Of 1,000 games over nets as bad as can be, 184 went wrong; now 2.
- **A photo does not end the game** - in a browser that hides what is painted the picture comes out empty, and the game goes on.
- **A window that is closed gives the program one picture more** - it hears `close` while it still runs, and can save.
- **Water does not blink when the number of pixels changes** - what mirrors read the light of the picture before, and that was thrown away with the
  other pictures when `render` took more or fewer pixels to keep its pace. It is kept for the one picture that needs it.
- **Games load fewer orbs** - a function a program has from C is its own name, and no longer brings an orb that has one like it. Every game had
  `folk`, `face`, `hair`, `cloth` and `voice` with it, 9 MB of source, for the word `live_on`.
- **`some` and `none` are refused for a record or a pair** - `choose first(xs)` on a list of records took the record for a maybe: the wrong arm
  ran, or the program fell. It was refused for numbers, texts, lists and tables already.
- **A page with large files beside it goes on where it is laid** (`--beside`) - a place that marks pictures made them longer, and the page stopped when
  one was used. The files are no longer pictures to anybody else.
- Many pictures drawn without a window no longer pile up until the graphics card stops.
- What stands still in a scene is not worked out anew in every step.
- **`text as result T` reads one value alone**: `"4" as result number`, `"[1, 2]" as result list of number`, a table or a word
  of a choice. Every such text was called wrong before, and `-> result number` did not agree with it.
- **What walks stays where it is when it is changed** - a value written on a thing in the scene while the game ran put it back to where the scene has it.
- **After `then` in a `choose` a line may write to a place**, `1 then p.x = 5`, take a pair apart, `require` and `defer`.
- **`_` may stand in more than one pair** that is taken apart in a function.
- **Two places change places on one line**: `xs[0], xs[2] = xs[2], xs[0]`, `p.x, p.y = p.y, p.x`, `t["k"], n = f()`. What
  stands to the right is worked out whole before anything is written.
- **A function may end with `loop:`** when it is left by `return` alone. It "gave no value" before.
- `a + b` with two `Vec3` names the type and says `add(a, b)`.
- **`xs.push(v)` on a line of its own** was built and did nothing. It says `xs = append(xs, v)` now, as `append` does, and so
  does `xs.add(v)`.
- **A pair is taken apart in parentheses too**: `(a, b) = ends(xs)`, `edit (a, b) = ...`, and in a lambda, `((name, n)): n * 2`.
  `p.0` says how it is written.
- **One fraction in a literal makes the rest fractions** also as rows, `[[1, 0], [0, 1.5]]` where `list of list of f32` is
  asked for, and when the fraction is an `f32` that comes after a whole number, `[0, x]` and `{"a": 0, "b": x}`.
- **`xs[add(edit xs)]`** works out the place first and then reads the list as it has become; it read the old one and stopped.
- **`Stack<text>{}`** says what an empty one of a type of one's own holds, as `Stack{} as Stack<text>` does.
- **A table may be written with whole numbers as keys** - `{1: "x"}`; and `t[1]` of a table written `{"1": "x"}` is no
  longer refused as a key that is not there. A key without quotes, a forgotten `:` and an `else` after a one-line `if`
  say what to write.
- **A case named inside a pattern is that case** - `some(plus) then` and `some(op(minus)) then` took every operator, as
  `plus` was a new name there. They ask now, patterns go as deep as the types do, `flag(true) then` works, and what the arms
  take together is counted through all of it.
- **A lambda with `choose` in it** takes along what a guard reads, and may have a pattern in a pattern.
- **`"{x else 0}"` is refused** - what stood after `else` in a hole was passed over without a word. `"{}"`, `type Shape:
  ring(r: f32)`, `sort(xs)`, `reverse(xs)` of a list and a name that two orbs export now say what to write instead.
- **A value may stand inside a pattern** - `wolf(3) then`, `some(1 to 9) then` and `bear(_, "Bo") then`. Some of them were
  refused, and `wolf(1 or 2) then` was taken for every wolf without a word; now it says to write `wolf(1) | wolf(2) then`.
- **`if … return` and `else … return` may end a function** - it was refused as "its body gives no value", though no way out was
  without one.
- **`values` gives what the table holds** - texts, lists, fractions and records came out as numbers that meant nothing (`dict`).
- **A table with `some(3)` in one place and `none` in another knows what it holds** - it could not be written out.
- **A function of one's own is that function** - one kept in a name inside another function, or taken as a parameter, brought in
  whatever orb had something by the same name, and then other names could be "exported by more than one orb".
- **A model made before there is a window says so** - it was a program that fell without a word. Now it says to make it in
  `start` of `show`, or after `card_start` (`gpu`).
- **A function that came in is given what its type says** - `f(3)` where `f: function(text) -> text` is a parameter or a field
  went through, and the program read the number as a text and fell. Now it does not compile.
- **A number that equals an address gives nothing back** - in a page the runtime's own memory lies among the program's values. A
  number in a slot, a list or a table that happened to be where it lay freed it, and later a slot had the wrong kind or the page
  stopped. The room of a table is safe the same way in every program.
- **A package cannot lead out of `orbs_pkg`** - one named `..`, also by a package that yours uses, made `orbit update` remove the
  whole project. Now `get` and `update` take letters, digits, `_` and `-` in a name.
- **`orbit native` builds on Linux** - two drawing functions were missing there, and no program came out.
- **A word given to a program is that word** - on Linux and Mac `run_command` and the others in `os` let the shell read
  `$HOME`, backticks and `"` in an argument, so a file name could run a command. On Windows a `"` or a last `\` broke the line.
- **A port that is taken is taken on Windows too** - `listen` in `net` said yes to a port that another program had, and the two
  shared who came. Now it fails, as on Linux and Mac, and `app_run` finds another port.
- **The status a web program gives is sent** - `app` made everything but 200 and 404 into 500.
- **Kerning in fonts that also move the letter** - `typeface` read the wrong number, or none, when a font's pairs say more than
  how far the pen goes.
- **`get_or` reads fractions out of a list in a table** - `get_or(begins, "x", [])` on a `table of list of number` gave whole
  numbers of nineteen digits when the list had been given a fraction, and compared wrongly, without an error.
- **`try` in a function with an `edit` parameter** - it may again send on the error of a `result` that holds something else than the function's own.
- **One value too many is refused** - `append(xs, 2, 3)` added the 2 and dropped the 3 without a word, and so did `has`, `part`,
  `contains` and most of what is built in.
- **`remove_tree` can no longer take a whole disk** - on Windows an empty path went through the root of the drive and deleted what lay there. A path
  that names no folder of its own (`""`, `/`, `C:\`, `..`) now deletes nothing, everywhere, and a folder that is a link goes without what it leads to.
- **`deterministic define` keeps its promise** - it let a function read the clock, the network and whatever an `external define`
  brings in, since it knew them by names they no longer had. The error now says what differs and through which function.
- **"Go to definition" finds what the project's own orbs declare** - it knew only the orbs that came with Orion, and went to
  the first name written alike. Now it goes to the very name that is meant: a field, a parameter, a name in a body. A file closed
  without being saved counts as it lies on disk, and a question the server does not know gets an answer instead of silence.
- **`orbit add json` adds the library** - it answered that there is no such orb, whichever one named, and wrote the line under
  whatever section came last. `orbit run` of a file without `main` says so before it builds, and leaves no file behind.
- **A land one walks through holds still** - each time a square or a tree came into sight, or a house got one piece more, the
  whole ground or all houses were drawn from one raw picture, and flickered. Tufts of grass and groves far off did always.
- What is thinner than a pixel that is drawn, as the slats of a fence, the bars of a window and ivy, no longer flickers when it
  stands still: `render` forgot it as soon as it was missed several pictures in a row.
- Shadows far away went dark for some pictures when something that moved had come to rest.
- A computer is drawn with fewer pixels already below 50 pictures a second, not first below 38.
- **A choice said in a generic function is said by its name** - one whose words carry nothing came out as a number.
- A table took a pair, a type of one's own or a fraction as a key and lost it, or ran out of memory. Any value but a function is
  a key now, by what is in it.
- What is not a number was written `-nan` on some machines. It is `nan` everywhere.
- `type Names = table of number` holds whole numbers where only whole ones are put in, as without the name.
- 100000000 was written `1e+08`. A whole number below 1e15 has all its digits.
- `require a(x) and b(y)` with functions that a record holds was refused as never true. A type may be called `Unit`.
- A fraction in a slot under `"b{i}"` made every key that is worked out one of fractions.
- Two `orbit run` of one program at once waited for nobody and could run half a file. A file of a project that is not its main
  one is built under its own name, and running it no longer stops the main one.
- **A list lent for one picture is not read in the next** - drawing with what `data` or `one` gave in an earlier picture
  stops the program and names the shader. The card read another list in its place before, and said nothing.
- **A whole number that an `f32` would change is refused** where it is written: `16777217` became `16777216`. `as f32` says
  that near is enough.
- **Nothing smears after what moves.** What the pictures before saw is held only where it is surely the same thing: what
  moves and cannot say how is drawn from this picture alone, and what was hidden is not believed. `tests/screen/ghost.or`
  holds what is drawn against the same moment without any picture before it.
- **Light goes along with what moves** in `render`: what light bounces is held by the same rule as the picture itself, and a
  box that is lifted no longer takes the shade from the ground with it.
- **`held_one` in `extras` tells how arms and legs were**, not only where the person stood, so nothing is left round who plays.
- **Mist lies on what is solid even when it is given to `draw_scene` after what one sees through.**
- **`list of Part<Around<g>>`** - types inside types may end together, as in `>>`.
- **`contains` reads past a zero byte** - it stopped there, and `index_of` did not.
- **A name at the top of a file is worked out once** - `book = read_book(embed "x.rules")` was read anew each time the name
  was used. What a function with a loop in it answers is now kept from the first time.
- **A code from a friend, a broken picture over the net, or a number without an end** in an effect or a mind no longer stops a
  game (`meet`, `stream`, `vfx`, `mind`).
- **`flex` in `flesh`** - a tight muscle no longer flings its flesh away when pictures are fewer than about forty a second.
- **`f(edit k.home.bag, edit k.home.chest)`** changes two parts of one value, however deep they lie. It is refused only
  when one of them lies in the other.
- **A parameter that holds a function** is called by its name also when two types have a choice of that name.
- **A function held in a name** is called with what it is given: it got the defaults of a declared function with the same
  name, and arguments given by name ended up in the wrong places. Names are refused there now.
- **A line that calls a function two orbs give out** - whether it leaves an answer that nobody looks at is asked of the
  one that `use` names, and not of the other.
- **`ability`** - rules that set each other off more and more no longer fill the memory, and no number in a book is too large to
  count with.
- **Effects start on telephones** - the shader that moved every mote was more than a phone's driver takes; it is four short ones.
- **One shader that a driver refuses no longer stops a page** - it is named, and the rest goes on.
- **The people of `crowd` tell where they were** in the picture before, so they are not smeared when they walk.
  `own_going` takes what has holes too, with `write_going`, and a pixel with holes is gone only where its fourth number is 0.
- **Logs and stones in `oldwood` lie still.** They read the wind from memory that was lent for one picture, so they swayed
  with whatever lay there later, and a page could stop.
- **Crowds in `throng` stand and walk calmly.** Who steps aside for a guest stays there instead of going to and fro, the last
  bit to a spot goes round others and never through a wall, who does not get through waits, and nobody goes from the floor
  to a spot outside it, straight through the houses.
- **`now_does` in `extras`** goes over softly also when one changes one's mind half way.
- **Light bounces under real clouds** - with the clouds of `heaven` the blocks of light lay in the wrong rows, and none came.
- **Leaves throw their shadows with an eighth as fine pieces**: a forest had 36 million triangles for the sun in each picture, and has 2.
- **Mist lies once on what is solid**, also when its look calls `in_mist`: trees went white.
- **The first picture comes sooner** where light bounces: 11 s instead of 14 on a software card, as the rays are followed by simpler code.
- **What moves leaves no trail**: with few pictures a second old copies of it hung in the air.
- **Nothing of the old place is left when all is another**, as when a world has come in.
- **Less for the program to do in each picture**: to keep where all was took a third of it in a forest, and now all but nothing.
- **A picture asked for with a size with fractions** made every `count` and `width` in the program one with fractions.
  `picture`, `light_picture` and `new_layers` keep whole sizes. The compiler's `--reals` says which function made which `number` one with fractions.
- **A folder read as a file** is an empty text and no longer ends the program with "out of memory".
- **What comes out of a slot is read as what it is used as** - `if slot_get("on")`, `slot_get("n") > 4`, and a slot as an
  argument, a field or an answer: truths and numbers there did not compile, or stopped the program.
- **`"{name is "x"}"` says `true`** and not 1, as a comparison of numbers does.
- **`d.act(2)` fetches no orb** that happens to have a function `act`, when `act` is a field that holds a function.
- **Whole numbers held as reals are written at once** and not by trying 17 lengths: about 40 microseconds each in a page.
- **Dividing a `u32` in a shader** was refused by strict Vulkan drivers: the shader was not quite SPIR-V.
- **`render` on a slow card** - the blocks of light and the shadows last for a time, not for a number
  of pictures, so a card that is late no longer gets more to do for each. A telephone saves on them
  before it draws fewer pixels, and does not keep fewer where that made nothing faster.
- **Clouds seen from below** were one even grey. They now hang lower in some places, let light
  through where they are thin, and are darker under each lump.
- **The sea of `examples/clouds`** cut what stands in it into hard streaks far away: waves that are
  smaller than a pixel now draw the mirror out instead.
- **A beard in `face` has fewer strands farther away**, as the hair has: each was drawn from any distance.
- **A program that closes its window in the middle of a picture** could end with "the graphics card
  would not show pictures in the window", or crash, on Linux: the picture was shown in a window that was gone.
- **A type of the program's own with the name of an orb's choices**, `type Kind: name: text` beside
  the `Kind` in `ui`, was refused with "this holds `Kind` and cannot take a `Kind`". A message about
  two types of one name now says where each is from: `Kind in ui`. The choices of a type that an
  orb keeps to itself are no longer in the way of anybody else's.
- **A value named as a choice** - with `block = 28` beside a type that has a choice `block`,
  `block` is the choice where that type is wanted, and 28 elsewhere. One went in as the other
  without a word. A number where a choice is wanted is now an error.
- **A page that calls into its program from the start** - it could come in half way through the
  first picture, while the card made its shaders, and end with `exit 70`. `orionScreen` now
  answers when the first picture is there, and later shaders are waited for between pictures.
- **`render` on a telephone** - pictures that were late while a land was laid out made it coarse for good. It gets its
  pixels back, holds 60 pictures a second and gives what is left to finer pixels.
- **`render` with few pixels** - a picture made more than twice as large no longer has hairs along its
  edges.
- **A choice with the name of a field** - `Weather.clear` was read as a number in a program where
  another type has a field `clear: f32`, so `water` and `weather` could not be used together.
- **`-> list of f32`** takes whole numbers, as `x: list of f32` does. So do a table and a `maybe`.
- **New names in the editor are quick again.** The server asked the compiler about every orb with a
  field of the same name, also when it was a variable that got the new name: up to 40 seconds.
- **A name set in a loop that collects**, or in an `if` that gives a value, is what is read there,
  also when the file has a value of that name. That one was read, without a word.
- **`edit b: f64 = 1`** holds 1.0. When an `if` could give it another value it held the bits of a
  whole 1, and was read as 5e-324.
- **A type that an orb keeps to itself** is not in the way of one by the same name that another orb
  gives out. A program that used both orbs was told to say which `Tile` it meant.
- **A parameter's default is worked out by the orb that wrote it.** `use ui (new_ui)` was not enough
  to call `new_ui()`, whose default calls `night`, and a default could not call what is private.
  It may read the parameters before it: `seed: number = length(t.all)` found `t` only where the
  caller had a `t` of its own.
- **A fraction out of a function that is handed over**, `apply(half, 5)` with `T` told by nothing else, was read as a
  whole number: 2 instead of 2.5.
- **`stone()` is the function `stone`** of an orb also where a type of the program has a choice `stone` that holds
  nothing. It was taken for the choice, and the message told of a field that is not there.
- **A number out of a list in a bare table**, `get_list(t, "k")[0]`, is a whole number where one is wanted. In a page a
  number below 0 came back as four billion, and `x: number = ..` was refused.
- **`define f(n: number = limit)`** finds `limit`, a value of the file. It was unknown there.
- **`x: number = slot_get(k)`** reads a number, and `x: f32` one of those.
- **Walking or printing a table with whole numbers for keys** stopped the program. Its keys read
  as texts, `t["5"]` finds what `t[5]` does, and a key that is no number may stand among them.
- **Whole numbers handed over where `f32` or fractions are wanted** become them, also in a list
  of lists, a table, a `maybe`, and a list that came from a field, `part`, `if` or `loop: collect`.
  Some of those were read as zeros. The bytes of a text go where a `list of number` is wanted.
- `orbit run` takes in what is saved while the first version is still being built. It was
  missed until the code was changed again.
- A picture that draws a great many kinds of things (more than 4,096 lists lent for one
  picture) no longer gets black fields on Windows and Linux.
- A generic record whose type is told only by a function in it (`fresh: function() -> game`)
  is made for what that function answers, and not for a number.
- A key that is down when a window opens is down in its first `Screen` too.
- **A whole number is no longer taken for the address of a value.** The heap let go of a word
  that looked like one when it was let go, also when it had been a number all along. In a web page,
  where addresses are small, that freed what was still in use and ended in "memory access out of
  bounds". Now all that holds a value writes down that it does, and lets go of only that.
- **A function taken out of a field of a generic type and given a name**, `take = made.step`,
  answers with the type the value says. It was a `number`, and an orb built without a word.
  `Mk{step: grow}` is a `Mk<Game>` by what `grow` answers with, so the type need not be written.
- **A function of the program's own named as one in an orb**, `draw`, no longer makes the
  compiler refuse a line that calls something else in that orb.
- **A choice in one orb no longer hides a function in another.** `play(edit s, tone(3))` was refused
  when an orb had a type with the choice `play`, also one it kept to itself. A call that no choice
  in sight has room for goes to the function, or to the builtin: `round(2.6)` beside `round(text, number)`.
- **`p: number = x` and `to_real(x)` hold 64 bits when `x` is an `f32`**, as `edit p: number = x` did.
  They went on with 32 without a word.
- **Two orbs may ask for the same function of C**, with an `external define` each.
- **A list or a table may keep functions of numbers with fractions**, and one taken out answers
  with its own type. One in a field of lists was called with the fraction cut off.
- **`words`** asked for an orb that is no longer there.
- **An `if` in a shader whose branches end in assignments** was refused with "a value is `void`".
- **`get_or` on a `table of f32`** failed in clang, and answers with what the table holds.
- **A function kept in a field of a generic type** answers with the type the value says: `t.begins(1)`
  in a `Trial<Game>` is a `Game`, not a number.
- **`choose` with whole patterns works on a number with a fraction**, which failed in clang.
- **A function without `->` answers with what its body ends in** also when that is a text with
  one value in it, a collecting loop, a table or what a builtin or a generic function answers.
  It gave an address before. Where the type cannot be told and the answer is used, the
  compiler asks for `-> type`.
- **`define half(x): x / 2` keeps the fraction of what it is given.** A parameter without a type
  took 0.25 as 0.
- **A fraction that is only handed over in a `require`, an `ensure` or a `defer`** was refused:
  the lines were never asked what numbers they hold.
- **`slot_get(key, d)` answers `d` when the slot is empty.** The second value was dropped, and
  a list came out as "out of memory". A builtin given more than it takes is now refused.
- **A parameter that is called goes before a choice of the same name**, `start(screen)`,
  also when the choice is in an orb the function does not know.
- **An `external define` may have the name of an orb's function.** A page with its own
  `external define clear()` did not build once any orb had a `clear`.
- **`collect` is as fast as `append`** where the loop stands for a value,
  `xs = loop i in 0 until n: collect i`. The list was copied for every item: 32,000 records
  took a second, and take under a millisecond.
- **A field is its type's own.** Whether a field holds fractions went by its name over the
  whole program, so `gpu` and `world`, which both have a `slot`, could not be used together.
- **A `u8` no longer cuts a wider number**: `70000 + b` was 56 and is 70200. A number written
  out still takes the type it stands beside, `b + 100`, and a name that only began as a `u8`
  refuses a wider number instead of cutting it.
- **`gpu` and `world` can be used in one program.** The place of a shader's input was read as a
  number with a fraction, and every field called `slot` became one with it.
- **A change is no longer lost on the line that saves the answer**: after `c.last = grow(edit c)`
  what `grow` changed in `c` is still there. So too in `xs = append(xs, f(edit xs))`,
  `n += f(edit n)` and `g(edit n, f(edit n))`. `n = f(edit n)`, where the answer takes the
  place of the change, is refused, as is `n, m = f(edit n)`, and so is `g(n, f(edit n))`, where either `n` could be meant.
- **Two orbs may each have a function, a type, a choice or a value of the same name.** Two
  types called `Scene` were refused, a `draw` in one orb decided whether the other's took
  fractions, and a value `stone` in the program took the place of a choice `stone` in an orb.
  Where a type of two orbs is meant from outside, `use scene (Scene)` says which.
- **`join` of many texts** is fast and small: 40,000 took 1.7 s and 2 GB, and takes 7 ms and
  13 MB. Memory that waits to be given back can no longer pile up behind a list that is copied.
- **`min`, `max`, `abs` and `clamp` answer with the kind of number they are given**, call
  by call, as does a function of one's own that only reckons with what it is given. One
  fraction given to `max` used to make every other call of it answer with one.
- **`each` over whole numbers** gave wrong numbers when `each` met a fraction elsewhere.
- **The same value spread before a branch and in it**, `P{..p, x: 1}`, was refused.
- **`round` of an `f32` works in a page.**
- **A `0` or `false` in JSON reads as 0.** `json_whole` answered an address.
- **`capture` answers with all a command says.** It was cut off at 64 KB.
- **A local binding shadows a same-named const.** Const inlining used to
  substitute `num`'s `e` into any body with its own `e`.
- **A closure call inside a short-circuit `and`/`or`** generated invalid LLVM.
  The phi-predecessor tracking named the branch's entry block instead of the
  closure's merge block.
- The LSP ate the first two characters of every diagnostic after the message
  separator narrowed.
- **`-x as T` is the minus of x made a T** - `-2147483648 as i32` came out positive, and `-1 as u8` was still -1; it is 255 now.
  `-(x as T)` takes the minus afterwards.
- **`app` keeps what is sent whole** - what came after a blank line in the body of a request was lost.
- **`squeeze` keeps every byte** - in a large text with letters that were very uneven in number, the rarest came back wrong.
- `unsqueeze` stopped the program when what it was given was not whole. It gives back what can be read.
- `<<`, `&` and the like on a number with a fraction said "not supported for f64 operands". It says now what to do.
- An answer in a `.talk` that says nothing stopped the game that read it. It is told with its place, as other faults are.
- A film with a scene that goes back to itself, with nothing to choose in it, hung the program.
- A shader for a pixel that writes in a list was told that its colour was wrong. It is told that only what counts may write.
- **Equal lists are equal wherever they lie** - `m is ok([3])`, `found() is some([3])` and `[[1.0]] is [[1]]` said no when one side held whole numbers and
  the other fractions, though `[1.0] is [1]` said yes.
- **An `else` goes with the `if` it stands under** - after a `choose` whose last arm held an `if` on one line, `else:` was taken by that `if`, and the program
  did the wrong thing without a word. Straight below an arm, `else` is what `choose` does with the rest.
- **Tuples and functions that are handed over** - `list of (f32, f32)` can be read without a crash. `(x): (x + 0.5, 2)` may be handed to what wants a
  tuple back, `(1.5, [])` may lie in a list of `(number, list of text)`, and `xs + [[2.5, 3]]` tells that `xs` holds fractions, as `append` does.
- **What stood beside no longer decides** - a choice that two types have is the one wanted there, and where nothing tells, the error says what to write.
  In a large program the answer of a function kept in a parameter or a field was taken for a number, and `seed: none` made other whole numbers fractions.
- **A generic function takes its types from where its answer lands** - also when it makes a function in its body, and when it is handed on, collected or spread
  into a record. The function inside took what it was given for plain numbers, without a word. Where nothing tells, the call is refused and says what to write.

### Removed
- **The old examples, and the kits that only they used** - `examples/` holds Orion Showcase, the game of the guide
  and `ten_coins`, and `kits/` holds `town` and `lampwood`. What tested the engine through them are small programs in `tests/` now. Every orb is left.
- The first WebAssembly backend (`orion prog.or prog.wasm orbs`). `orbit web
  prog.or` builds for a page, with the same compiler and runtime as everything else.
- The `scheduler` orb and the async orb's timer-queue block. All of it was the
  pre-task workaround; nothing used it once real tasks landed.
- The orbs `ori`, `overlay`, `raster` and `glyphs`, and the part of `typeface` that drew letters into a list of pixels.
  Only they used each other: `render` and `ui` draw everything on the graphics card.

## [0.1.0] - 2026-07-28

First public release. A self-hosting compiler, the `orbit` project tool, a
standard library of orbs, a Language Server, and the Field Guide with every
sample compiled in CI.

Green on Linux and Windows: a bare-checkout bootstrap from the committed seed,
a 151-program suite, a negative suite, and a feature-combination matrix.

Known gaps at the time: `push` copied, resumable effects were Windows-only, and
the macOS paths were written but untested.

[0.1.0]: https://github.com/Lone-Lodge/orion/releases/tag/v0.1.0
