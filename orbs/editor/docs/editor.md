# editor

The engine's editor, inside the game while it runs. It is a desk and nothing more: all that stands on it is a tool, and a
tool of your own is made in the same way as the engine's.

A game on [`engine`](../../engine/docs/engine.md) has it by itself while it is worked on. **F1**, the key under escape,
or three fingers on a telephone opens it. Nothing of it lies over the game until then, but for a line on how to open it the first time.
**F4** asks an AI at what one points at, without opening it: [`helper`](helper.md). The menu of such a game has the editor too, as **Editor**; a menu of your own calls `show_editor`.

**With fingers**: a tool in the hand has one finger, and two that are drawn over the picture turn the view. Spread them to go
ahead, bring them together to go back. On a telephone all the tools share one sheet, below, or to the right when it lies down;
its name at the top lists the others, and
the button in the header folds it away. What is in the hand stays there.

- **Scene**: the things as a constellation. Press one there or in the picture. Its arrows move it, its rings turn it, and the
  squares past the arrows make it larger, the white one all ways at once. A turn stays a moment at each eighth.
- **Add**, under the tree: balls, boxes, lamps, text, and every `template` in the scene's file. So a `template wolf:` there
  is a wolf to add. It comes in the middle of the picture, and is written last in the file.
- **Changes**: what is another in the scene than when the game began, whoever did it. A star is on what somebody else did: an
  AI over the bridge, or one who wrote in the file. The tick keeps a change, the bent arrow puts it back and leaves the
  others, and the three bars show the game as it was before them all.
- **Library**, from the orb [`library`](library.md): pictures of the models and materials the game has, to press or to drag in.
- **Material**, from the orb [`coating`](coating.md): balls of surfaces and of wear, as gold, glass, moss and mud, to drag onto things or paint with.
- **Mixer**, from the orb [`mixer`](mixer.md): how loud each group of sounds is and what it goes through, and moods as combat or under water.
- **Sound places**, from the orb [`ambience`](ambience.md): a box pulled over the ground, with a sound, a ring and a mood of its own.
- **Cost**, from the orb [`cost`](../../profiling/docs/cost.md): what each part of the game takes of a picture, on the card and in the program.
- **Timeline**, from [`travel`](../../engine/docs/travel.md): draw a way in the picture for the chosen thing, and pull its stops to when it is to be there.
- **Ask AI**, from the orb [`helper`](helper.md): write what you wish for, and an AI changes the scene while you watch.
- **Code**, from the orb [`code_tool`](code_tool.md): the line that makes the chosen thing, to read and to change.
- **Views**: `From above`, `From the front`, `From the side` and `Free view` are pictures of the scene beside the game's. Press and pull things in any of them;
  the right button and the wheel turn and move that view. They cost nothing while they are away, and rest while nothing moves.
- **Layouts**, the grid at the top, or Space: `Four views`, `Animate`, and how you set the desk yourself, kept under a name for every game.
- **Windows**: pull a tab out of the window, or press the arrow beside its cross, and the tool has a window of its own, also on another screen. More tabs can be
  put in it. Close it and they go back. Layouts keep them too. On Windows and Linux; a page and, so far, a Mac have one window.
- **Values**: what the chosen thing is made of. They come with it and go with it, over the side of the picture where the thing is not. A tool made with `of_chosen: true` does so too, and one with `grips` lets the hand take hold of the thing itself in the picture, as a flame. A change is in the game at once and in the scene's file.
- **Dials**: every [`dial`](../../live_link/docs/dial.md) in the program, with a blue star on what is not as the code says.
- **Time**: the last pictures as a sky, where the slow ones are stars. Pause, take a step, go back a second.
- **Console**: what was said, the newest first, and a line for commands: `things`, `dial wind 5`, `change hall.lamp light.reach 9`.
  `help` lists them. Up takes back what was sent before.

**Play**, in the header, and there is no mode for it: the game is the same one that is edited. Play lets time go, Pause holds
it, and the square goes back to how the game was when Play was pressed. What was changed in the scene meanwhile stays.
**The camera** beside them flies about freely while the game stays as it is, also when time stands still: W A S D, E up and Q
down (with something chosen, while the right button is held, which also begins to fly), shift for faster, drag to look, the wheel for nearer, and F goes to the chosen thing. The game hears nothing of it.
The arrow beside it looks straight from above, from the front or from the side, at what is chosen or else at what one saw: nearly without perspective,
and what stands in front is left out. There the hand moves along the picture and the wheel goes nearer. **Keep this place** keeps where the
eye is to the next run.

Whoever asks over the bridge, as an AI, has the same: `play`, `rewind`, `eye harbour.lamp`, `eye above`, `eye front`, `eye side`, `eye 0 2 8 0 1 0`, `eye game`.

**Several scenes at once** ([`tabs`](tabs.md)): beside the game's name stand those that are open, and the arrow after them has the others, a new one, and what can be
done with this one. They are in the ring that Space opens too, and **Ctrl Tab** goes to the next. Each has its own changes to undo, its own chosen thing and its own view, and what is
copied in one is pasted in another. Only the one you see is drawn. The others rest where they were left, but for those that **go on when you leave them**.

**The magnet** in the header lets what is pulled go in steps: so many centimetres, so many degrees, each set beside it. So does what is let go from the Library, and what is pasted. What stands on
something also lies close to the side of what it comes near, as a chest to a wall. **Ctrl** has it the other way while one pulls.

Press with **Shift**, in the picture or in the tree, to choose several, or pull with Shift for a frame round them. For a finger there is a tick under the tree: while it is lit each press takes one more.

**A press on a thing in the picture** chooses it. **Space** or the **right button** on it opens a ring round the hand with what can be done with it: copy, turn, raise, sink, hide, lock, remove, and what the tools
have for just that thing, as another style for a wall. **Ask AI** in it is a field right there, where "this" is the thing. The ring is in nobody's way: a pull in the middle takes the thing
along, and it goes when the hand does. How far it has gone is by the hand, and digits typed while one pulls say just how far: metres along an arrow, degrees round a
ring, how long a side is to be. Esc puts it back. With several chosen the ring is for all of them.

**Space** opens a ring round the mouse, in every game: point at what you want, or **write what it is called** and press Enter. Over a thing it has what is done with that, and over the ground all
there is to take: the empty hand, the pens of what the game builds with, the brush, things to put right there, and the editor's own. "Everything" goes from the one to the other, and what is written is looked for in both,
among the things of the scene, the dials and the tools. What other programs call it is found too, as `cube`, `rotate` and `light`: the words are in [`words.told`](../words.told). The key that does the same by itself stands beside each name. **F2**, **Ctrl F** and **Ctrl K** open it too. What is taken is in the hand whether its tool is on the desk or not, and Esc puts it down.

**Template** in the ring makes a template of the thing, so that many can be made from it. When one of them is changed, **Change all** gives the change to every other;
where each stands is its own. Both are in the menu of the tree too.

**A finished game** is made while one goes on: *Finished game for Windows*, *for the web* or *for Android* in the search or under Space, under `orbit run`. It is `orbit package`, and
where it lies is said when it is ready.

**Tab** puts everything away but the picture, and brings it back. The rings, the keys and F2 work as before.

The **right button** on a thing in the tree brings up what can be done with it: look at it, rename, duplicate, copy, hide, lock, group
(**Ctrl G**), move out one step and delete. What is locked is not met by the hand in the picture, and is neither moved nor taken out: a ground, a wall behind
everything. What is hidden has a shut eye in the tree, to press on. Pull a row to put it before or after another, where the line shows, or on another to have it in that one: it stands where it stood in the world.
What is put in a thing goes with it when that is moved. A game that finds a thing by its name has to be told the new one itself.

Keys go to the thing that is chosen, when nobody writes in a field: **W** to move it, **E** to turn it, **R** to make it larger and **Q** for all three at once, **Delete**, **Ctrl D** for one more, as far on as the last copy was moved, so that a fence or a stair is that key a few times, **Ctrl C, X, V** (what
is copied is the thing as text, so it can be pasted in another game or in a mail), **Alt** and pull for a copy, **Ctrl Z** and **Ctrl Y**,
**F** to go to it, **End** for down on what is under, **H** to hide it, arrows and page up and down for a bit at a time, and **Esc** to let
go of it. The tool Keys, in the list of tools, has them all. With nothing chosen they are the game's. **Ctrl P** is Play and Pause.

At first there are the scene, the values of what is chosen and the library. A tool whose pen or brush is in the hand stands there as long as it is held, and the others are a word away in the ring. The button
to the right in the header lists them all, to put there or away, and folds the sides. The one beside it has the layouts: **As it was at first**, and **All tools** with every one. A side that is folded has a flap at its edge that opens it.

What is written in the ring searches: things, dials and tools, all in one place. `Put away Console` and `Show Console` are found there too.
Under `orbit run`, `learn flora.pine` opens the documentation in the browser at that name. The edges
between the tools are pulled by their grips, and the signs in the header fold a whole side.

**A tool is pulled by its tab** to where it is to be. In the middle of another place it shares that, among its tabs; at an edge of
it the place is split; and at the edge of the game it lies beside all of that side. Where it would go is lighter while it is held, and over
the middle of the game nothing happens. Where there is no room for every name, the tabs behind show their icon.
How the desk is set is remembered for each game. On a telephone the tools share one sheet, which folds too.

The game has the room between the tools, and no more of it is drawn.

## What one can do, a line each

A **deed** is one thing to do. It stands by its icon in the ring round a thing it fits, in the ring that Space opens and in the search, and the game shows what would
come of it while one only points at it. A press writes it in the scene, as one change to undo. This is all it takes, in a game or in a file of an orb that begins `with engine`:

```orion
use engine
use editor

define editor_tools() -> list of Tool<OrionGame, Has<Own> >: [quick("Effects", [
    deed_values("Embers", "Effects", {"paint": "(1, 0.4, 0.1)", "coat.glow": "3"}, sign: "fire"),
    deed_number("Glow", "Effects", "coat.glow", 0, 8, sign: "light"),
    deed_there("Lantern", "Lights", "form = ball(0.3)\ncoat.glow = 4", sign: "light", up: 0.3)])]
```

The first word is its name and the second its kind. Those of one kind stand together in a ring outside the first one, whoever they come from: a new line with "Effects" is
beside those there are.

| | |
|---|---|
| `deed_values(name, kind, values)` | gives a thing these values. `none` takes one away |
| `deed_number(name, kind, field, least, most)` | a number of a thing, pulled out with the hand |
| `deed_there(name, kind, lines, up:)` | puts a thing where the hand is: `lines` is what stands in it in a scene |
| `deed(name, kind, would)` | `would(w, path)` works out what comes of it, or `none`: `some(would_change(path, values))`, `would_wear`, `would_add` |
| `deed_pull(name, kind, least, most, now, would)` | the same with a value: `now(w, path)` is what it is, and `would(w, path, value)` what comes of another |
| `deed_done(name, kind, does)` | what is not written in the scene and not seen before: `does(w, on)` gives the changed `w`. To take a pen in the hand, or to stop a figure. With `needs: false` it does not need a thing, and with `pull: some(DeedPull{..})` it is done for each value while the hand pulls |

All but `deed_there` take `fits: (w, path) -> truth` for which things they are for, as `value_there(w, path, "light.reach") is not ""`. `sign` is an icon of the orb `ui`; without it, the name's own. A colour as `"#a05a3c"` is a sign too, and so is a picture:
`picture_sign("oak", sheet)` from [`toolbelt`](toolbelt.md). Make the picture in `deeds(w)` of `with_deeds`, once: there is no graphics card yet when
the tools are listed.

**A window beside the ring** shows by itself what the deed gives while it is pointed at, on a ball, on a floor, as it moves:
`with_preview(deed_values("Oak", ..), (w, on) -> Showing: in_studio(..))`, see [`preview`](preview.md). The same window stands among the
parts of a panel with `preview(name, shows, wide, tall, word)`, where a pull turns it.

**A value is pulled** to the side: press in the ring, pull, and let go where it is right. A press without a pull lets it follow the hand until the next press. Esc or the right button has it as it was.

Shortest of all, when it only gives values: `system moods() -> list of PlayDeed`, see [ENGINE.md](../../../docs/ENGINE.md).

`quick(name, deeds)` is a tool with no panel and no place on the desk. One that has a panel gets them with `with_deeds(tool, deeds)`, where `deeds(w)` is asked while a ring is opened, so that they may be others at other times.

## A tool of your own

```orion
use engine
use editor
use ui

singleton Pack: wolves: number = 3, calm: truth = false

type Pressed: more_wolves, calmer

define editor_tools() -> list of Tool<OrionGame, Has<Own> >: [wolves_tool()]

define wolves_tool() -> Tool<OrionGame, Has<Own> >:
    tool("Wolves", right_side,
        (w: Worked<OrionGame, Has<Own> >, _room: Vec2) -> list of Part<Pressed>: [
            words("{w.game.now.game.pack.wolves} awake"),
            toggle("Calm", w.game.now.game.pack.calm, calmer),
            button("One more", more_wolves)],
        (w: Worked<OrionGame, Has<Own> >, did: Did<Pressed>) -> Worked<OrionGame, Has<Own> >: wolves_did(w, did))

define wolves_did(before: Worked<OrionGame, Has<Own> >, did: Did<Pressed>) -> Worked<OrionGame, Has<Own> >:
    edit w = before
    choose did.what:
        calmer then:
            w.game.now.game.pack.calm = did.on
        more_wolves then:
            w.game.now.game.pack.wolves += 1
    w
```

It shows anything [`ui`](../../ui/docs/ui.md) has, with words of its own type, and knows of no other tool. An orb can bring one in
its file that begins `with engine`, as [`nursery`](nursery.md) does.

| `Worked` | what a tool may look at and change |
|---|---|
| `game` | the game itself |
| `live` | the [`live_link`](../../live_link/docs/live_link.md) to the scene's file: `change_thing(edit live, path, "at", "(1, 0, 2)")` |
| `desk` | `desk.inside.chosen` is the path of what is chosen, `desk.seen` its values, `desk.said` the log, `desk.paces` the last pictures |

| | |
|---|---|
| a tool | `tool` `Tool` `ToolSide` (`left_side`, `right_side`, `under_side`) `Worked` |
| what it can do | `deed_values` `deed_number` `deed_there` `deed` `deed_pull` `deed_done` `with_preview` `with_deeds` `quick` `value_there` `Deed` `DeedAt` `DeedPull` |
| what helps it | `sign_button` a sign to press, `kept_note` and `with_note` `with_new_thing` `place_let_go` `thing_let_go` what it remembers while the program runs |
| the engine's own | `engine_tools` `scene_tool` `values_tool` `dials_tool` `time_tool` `changes_tool` `console_tool` |
| several scenes | `SceneTab` `SceneDo` `DeskSeat` `desk_seat` `take_seat`, for `tabs` |
| in a loop of your own | `Desk` `new_desk` `edit_turn` `draw_desk` `show_editor`, `Flying` `flies_at` `flies_fov` `flies_near` for the free camera in `desk.flies` |

A part of a tool that is made with `drag` can be let go over the game. The tool hears of it as of a press, with what it was in
`did.carried`, and `place_let_go(w.desk, up)` and `thing_let_go(w.desk)` say where in the world that was. `with_new_thing` puts
something in the scene there.

While it is still held a tool can say what would come of it, and the game shows that as if it was so already: give the `Tool` a `would`,
which answers `would_add(written, place)` with a thing as a scene by itself, `would_wear(path, material)`, or `would_change(path, values)`. It is seen in games that
draw with `show_things`; in others the part itself goes with the mouse.

Its icon is the one the orb `ui` has for its name; `tool(..., sign: "character")` says another.

What a tool can be searched for is given afterwards: `Tool{..tool(...), finds: names_with, goes: go_to}`,
and `entered: some(sent)` says what Return does in a field of it: `sent(w, word)`, where `word` is the field's own as text.
`about: (w, within) -> ...` is what a tool can do with the thing that is chosen, as `ToolKind`s of [`toolbelt`](toolbelt.md) for the ring round it: with `""` those of the first ring, and with the
name of one of them what stands in the ring that opens within, `[]` for none. One called as the editor's own, as `Copy`, is there instead of it. `does: (w, name) -> ...` does what was pressed. A tool that sets `desk.aside` to its own
name there shows its `over` beside the thing, at `desk.aside_at`.

`over: some(shows)` is what a tool shows over the picture while it has the hand, made with `over` of `ui`. `offers: (w) -> ...` is what a tool has in the ring that Space opens, as
`ToolKind`s, and `takes: (w, name) -> ...` takes what was pressed there in the hand. Two tools that call a kind the same share it. With `to_game` it is a pen of the game's own: the game gets all that is done in the picture while it is in the hand.

In a loop of your own, call `edit_turn` once a picture before the steps, and give the game `desk.left`; call `draw_desk` when all
else is drawn.

## Watch out for

- **In a game that is handed over there is nothing to open**, as there is no bridge.
- **The tools lie over the picture**, which is drawn as large as before behind them.
- The view of a tool is made anew for each picture while the editor is open, so let it work out little. For many rows
  there is `long_list`.
- A tool that has no parameters to tell which game it is for says it in its type, as `Tool<Game, Parts>` above.
