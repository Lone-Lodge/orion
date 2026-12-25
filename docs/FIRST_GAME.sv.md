# Gör ditt första spel

Från en tom mapp till ett färdigt spel att ge bort: en liten stad i skymningen, en figur
som går i den, och lyktor att tända. Allt som behövs står på den här sidan, och hela spelet
är under 200 rader.

Du behöver Orion på datorn. Hur man bygger det står i [README](../README.md#build): en rad i
en terminal. Kommandot heter sedan `dist/orbit.exe` i Orions mapp, även på Mac och Linux. Här
skrivs det bara `orbit`.

**Så läser du.** Varje steg har kod att lägga till i `lyktorna.or`. Finns det redan något
med samma namn i filen, så byt ut det mot det nya. Var i filen det står spelar ingen roll,
men `use` ska stå överst.

## 1. En värld av linjer

Gör en tom mapp och lägg två filer i den. Den första är världen:

```island.scene
# Spara den här filen medan spelet går, så ändras världen.

thing himmel:
    hour = 17.3

line mur:
    points = [(-14, 0, 2), (-12, 0, 12), (0, 0, 15), (12, 0, 11), (15, 0, 0)]

line stig:
    kind = "road"
    points = [(0, 0, 24), (0, 0, 8), (-3, 0, -2), (2, 0, -14)]

line hus:
    kind = "house"
    points = [(4, 0, 2), (10, 0, 1)]

template line:
    kind = "wall"
    points = []
```

`hour` är klockan. En linje är en rad punkter, där det första talet är åt höger, det andra
uppåt och det tredje mot dig, i meter. `line mur` betyder: en sak som heter `mur`, gjord av
mallen `line` längst ner.

Den andra filen är spelet, `lyktorna.or`:

```orion
use option (unwrap_or)
use play
use render
use rules (Form, Line, build, drawn, form_mesh, pieces, town_rules)

# Vad en sak i island.scene kan ha.
type Parts: hour: maybe f32, kind: maybe text, points: maybe list of Vec3

# Allt som ändras medan man spelar.
type Game: hour: f32, town: list of Built

define new_game() -> Game: Game{hour: 12, town: []}

# Så hög är marken. Här är den platt.
define ground(_place: Vec3) -> f32: 0

# Lägger in världen i spelet: när det börjar, och varje gång filen sparas.
define stand(before: Game, scene: Scene<Parts>) -> Game:
    edit g = before
    edit lines: list of Line = []
    loop i, thing in scene.things:
        has = thing.has
        if has.hour is not none: g.hour = unwrap_or(has.hour, 12)
        if has.kind is not none: lines = append(lines, drawn(i, unwrap_or(has.kind, ""), unwrap_or(has.points, [])))
    g.town = build(lines, ground, town_rules)
    g

# En sextiondels sekund.
define step(before: Game, _s: Screen) -> Game: before

# Det som ligger på grafikkortet.
type Art: render: Render, land: list of Copies, forms: list of Model

forms = [Form.block, Form.stone, Form.wedge, Form.pillar, Form.cone]

define prepare(_s: Screen) -> Art:
    Art{render: new_render(), land: land_and_sea(), forms: loop form in forms: collect model(form_mesh(form))}

# Ön, och havet runt den. Det blanka speglar himlen.
define land_and_sea() -> list of Copies:
    block = model(box_mesh(vec3(1, 1, 1)))
    island = copy(vec3(0, -2, 0), vec3(60, 4, 60), vec3(0.15, 0.24, 0.05))
    sea = copy(vec3(0, -2.6, 0), vec3(2000, 4, 2000), vec3(0.02, 0.1, 0.14))
    [copies(block, keep_data([island]), matte), copies(block, keep_data([sea]), Material{..matte, rough: 0.25, grain: 0})]

# En bild.
define draw_game(g: Game, before: Art, s: Screen) -> Art:
    edit art = before
    draw_scene(edit art.render, view(s, eye_of(g, s), day(g.hour), lamps_of(g)), seen_in(g, art))
    art

define eye_of(_g: Game, s: Screen) -> Eye: eye_round(vec3(0, 2, 4), s.time * 0.1, 0.4, 34)

define lamps_of(_g: Game) -> list of Lamp: []

# Allt som syns.
define seen_in(g: Game, art: Art) -> list of Copies:
    art.land + stones_in(g, art)

# Reglerna gör stenar, plankor och takpannor av linjerna, i fem former.
define stones_in(g: Game, art: Art) -> list of Copies:
    loop i, form in forms: collect copies(art.forms[i], data(pieces(g.town, form)), matte)

# Vad `orbit ask` får veta om en sak. Ingenting, tills du vill.
define has_now(_g: Game, _path: text) -> maybe Parts: none

define main():
    play(Play{title: "Lyktorna", scene: embed "island.scene" as Scene<Parts>, file: "island.scene", fresh: new_game, stand: stand, has_now: has_now, step: step, prepare: prepare, draw: draw_game})
```

Starta det, och låt det vara igång:

```sh
orbit run lyktorna.or           # i ett fönster
orbit run --page lyktorna.or    # eller på en sida i webbläsaren
```

**Prova nu.** Ändra `hour` till 9 och spara. Flytta en punkt i muren. Lägg till
`line torn:` med `kind = "house"` och två punkter. Stigen får en port där den går genom muren,
och husets dörr hamnar mot stigen: det sköter reglerna.

## 2. En figur man styr

Figuren är en kropp bland andra kroppar, så marken och stenarna måste också vara det. Allt
sådant får bo i en egen typ, `Walk`:

```orion
use camera (Actor, Camera, from_behind, new_camera, way_on_ground)
use physics

# Den som går, och det den kan stå på och gå emot.
type Walk: who: World, bodies: Column<Body>, space: Space, crowd: Crowd, heroes: Column<Hero>, me: Id, camera: Camera, steering: Steering

type Game: hour: f32, town: list of Built, walk: Walk

start = Vec3{x: 0, y: 0, z: 21}

define new_game() -> Game: Game{hour: 12, town: [], walk: new_walk([], start)}

define new_walk(town: list of Built, at: Vec3) -> Walk:
    edit w = Walk{who: new_world(), bodies: new_column(), space: new_space(vec3(0, -9.81, 0)), crowd: new_crowd(), heroes: new_column(), me: Id{slot: 0, turn: 0}, camera: new_camera(), steering: new_steering([action("jump", ["space", "south"], "Hoppa")])}
    island = create(edit w.who)
    put(edit w.bodies, w.who, island, fixed(box(vec3(60, 4, 60)), vec3(0, -2, 0)))
    stones = loop p in pieces(town, Form.stone) + pieces(town, Form.block): collect piece(box(p.size), p.at, p.turned)
    if length(stones) > 0:
        walls = standing(edit w.space, stones)
        all = create(edit w.who)
        put(edit w.bodies, w.who, all, fixed(walls, vec3(0, 0, 0)))
    w.me = create(edit w.who)
    put(edit w.crowd.figures, w.who, w.me, figure(person(1.75), at, vec3(0, 0, -1), vec3(0.7, 0.3, 0.12)))
    put(edit w.heroes, w.who, w.me, new_hero())
    w

define me(w: Walk) -> Figure: w.crowd.figures.items[w.me.slot]

# Tangenter, handkontroll eller fingrar blir steg, och kameran följer med bakom.
define walked(before: Walk, s: Screen) -> Walk:
    edit w = before
    st = steered(edit w.steering, s)
    way = way_on_ground(edit w.camera, st.go.x, st.go.y)
    hands_to(edit w.heroes, w.who, w.me, Hands{..no_hands(), way: way, run: st.fast, jump: wants(st, "jump")})
    move_heroes(edit w.heroes, edit w.crowd, edit w.bodies, edit w.space, edit w.who, s.step)
    lead(edit w.crowd, edit w.bodies, w.who, ground, s.step)
    simulate(edit w.bodies, edit w.space, w.who, s.step)
    catch_up(edit w.crowd, edit w.bodies, edit w.space, edit w.who, s.step)
    # Den som gick i havet börjar om vid stigen.
    if me(w).at.y < -4: put_hero(edit w.heroes, edit w.crowd, edit w.bodies, edit w.who, w.me, start, vec3(0, 0, -1))
    now = me(w)
    clear = (from: Vec3, way: Vec3, far: f32) -> f32: free_way(w, from, way, far)
    _ = from_behind(edit w.camera, Actor{at: now.at, face: now.ahead, high: 1.6, speed: now.speed}, st.look.x, st.look.y, clear, s.step)
    w

# Hur långt det är fritt, så att kameran inte hamnar i en vägg.
define free_way(w: Walk, from: Vec3, way: Vec3, far: f32) -> f32:
    choose ray(w.bodies, w.space, w.who, from, way, far, 0.2):
        some(hit) then hit.far
        none then far
```

Sedan får spelet gå med figuren, och se med dess kamera. I `stand` är det en ny rad, den
näst sista:

```orion
define stand(before: Game, scene: Scene<Parts>) -> Game:
    edit g = before
    edit lines: list of Line = []
    loop i, thing in scene.things:
        has = thing.has
        if has.hour is not none: g.hour = unwrap_or(has.hour, 12)
        if has.kind is not none: lines = append(lines, drawn(i, unwrap_or(has.kind, ""), unwrap_or(has.points, [])))
    g.town = build(lines, ground, town_rules)
    g.walk = new_walk(g.town, me(before.walk).at)
    g

define step(before: Game, s: Screen) -> Game: Game{..before, walk: walked(before.walk, s)}

define eye_of(g: Game, _s: Screen) -> Eye: g.walk.camera.eye

type Art: render: Render, land: list of Copies, forms: list of Model, limb: Model

define prepare(_s: Screen) -> Art:
    Art{render: new_render(), land: land_and_sea(), forms: loop form in forms: collect model(form_mesh(form)), limb: model(stone_mesh(vec3(1, 1, 1), 0.2))}

define seen_in(g: Game, art: Art) -> list of Copies:
    art.land + stones_in(g, art) + figure_in(g.walk, art)

# Varje ben i kroppen ritas som en rundad kloss.
define figure_in(w: Walk, art: Art) -> list of Copies:
    all = skeletons(w.crowd, w.bodies, w.who)
    loop k in 0 until bone_count: collect copies(art.limb, data(bones(w.crowd, w.who, all, k)), matte)
```

Gå med W A S D eller pilarna, spring med skift, hoppa med mellanslag och se dig om genom att
dra med musen. En handkontroll fungerar också. Hoppa mot muren och fortsätt framåt, så klättrar figuren.

## 3. En egen modell

Rita en lykta i [Blender](https://www.blender.org), ungefär en halv meter hög, och spara den
bredvid spelet: *File, Export, glTF 2.0*, formatet *glTF Binary (.glb)*, namnet `lantern.glb`.
Vill du vänta med det finns en färdig i [`examples/first`](../examples/first).

Lägg till några lyktor i `island.scene`:

```island.scene
lantern porten:
    at = (1.3, 0, 18)
lantern dorren:
    at = (7, 0, -3)
lantern udden:
    at = (-12, 0, -12)
lantern muren:
    at = (-9, 0, 9)

template lantern:
    at = (0, 0, 0)
    light = 8                   # hur långt den lyser, i meter
```

De är släckta, och den man kommer nära tänds:

```orion
type Parts: hour: maybe f32, kind: maybe text, points: maybe list of Vec3, at: maybe Vec3, light: maybe f32

type Lantern: path: text, at: Vec3, light: f32

type Game: hour: f32, town: list of Built, walk: Walk, lanterns: list of Lantern, lit: list of text

define new_game() -> Game: Game{hour: 12, town: [], walk: new_walk([], start), lanterns: [], lit: []}

define stand(before: Game, scene: Scene<Parts>) -> Game:
    edit g = before
    edit lines: list of Line = []
    g.lanterns = []
    loop i, thing in scene.things:
        has = thing.has
        if has.hour is not none: g.hour = unwrap_or(has.hour, 12)
        if has.kind is not none: lines = append(lines, drawn(i, unwrap_or(has.kind, ""), unwrap_or(has.points, [])))
        if has.light is not none: g.lanterns = append(g.lanterns, Lantern{path: thing.path, at: unwrap_or(has.at, start), light: unwrap_or(has.light, 8)})
    g.town = build(lines, ground, town_rules)
    g.walk = new_walk(g.town, me(before.walk).at)
    g

define step(before: Game, s: Screen) -> Game:
    edit g = before
    g.walk = walked(before.walk, s)
    loop l in g.lanterns:
        if not has(g.lit, l.path) and distance(l.at, me(g.walk).at) < 1.5: g.lit = append(g.lit, l.path)
    g

type Art: render: Render, land: list of Copies, forms: list of Model, limb: Model, lantern: GlbModel

define prepare(_s: Screen) -> Art:
    Art{render: new_render(), land: land_and_sea(), forms: loop form in forms: collect model(form_mesh(form)), limb: model(stone_mesh(vec3(1, 1, 1), 0.2)), lantern: on_card(model_in(embed "lantern.glb"))}

# Modellen ur filen. Är filen trasig sägs det i terminalen, och inget ritas.
define model_in(bytes: text) -> Glb:
    choose read_glb(bytes):
        ok(it) then it
        error(why) then:
            print_line(why)
            Glb{parts: [], nodes: [], grips: [], movements: [], images: []}

define seen_in(g: Game, art: Art) -> list of Copies:
    lanterns = loop l in g.lanterns: collect copy(l.at, vec3(1.5, 1.5, 1.5), if has(g.lit, l.path) then vec3(1, 1, 1) else vec3(0.1, 0.1, 0.12))
    art.land + stones_in(g, art) + figure_in(g.walk, art) + copies_of(art.lantern, data(lanterns))

define lamps_of(g: Game) -> list of Lamp:
    loop l in g.lanterns where has(g.lit, l.path): collect Lamp{at: add(l.at, vec3(0, 1, 0)), reach: l.light, colour: vec3(3, 1.6, 0.5)}
```

## 4. Ett eget ljud, och ord på skärmen

Spela in något kort och spara det som `chime.wav` bredvid spelet, eller ta det i
[`examples/first`](../examples/first). Det hörs när en lykta tänds, därifrån där den står.

```orion
use sound (listen_from, new_speakers, play_at, read_wav, recorded, speak, steady)

type Art: render: Render, land: list of Copies, forms: list of Model, limb: Model, lantern: GlbModel, chime: Sound, speakers: Speakers, heard: number, ui: Ui

# `heard` är hur många tända lyktor som har hörts. Den börjar högt, så att inget ringer
# för dem som redan är tända när spelet öppnas.
define prepare(_s: Screen) -> Art:
    Art{render: new_render(), land: land_and_sea(), forms: loop form in forms: collect model(form_mesh(form)), limb: model(stone_mesh(vec3(1, 1, 1), 0.2)), lantern: on_card(model_in(embed "lantern.glb")), chime: sound_in(embed "chime.wav"), speakers: new_speakers(), heard: 1000, ui: new_ui()}

define sound_in(bytes: text) -> Sound:
    choose read_wav(bytes):
        ok(it) then recorded(it)
        error(why) then:
            print_line(why)
            steady(0)

define draw_game(g: Game, before: Art, s: Screen) -> Art:
    edit art = before
    eye = eye_of(g, s)
    draw_scene(edit art.render, view(s, eye, day(g.hour), lamps_of(g)), seen_in(g, art))
    listen_from(edit art.speakers, eye.from, norm(cross(sub(eye.at, eye.from), vec3(0, 1, 0))))
    many = length(g.lit)
    if many > art.heard:
        loop l in g.lanterns where l.path is g.lit[many - 1]: _ = play_at(edit art.speakers, art.chime, l.at, 3)
    art.heard = many
    speak(edit art.speakers)
    _ = ask(edit art.ui, s, words_on(g, s))
    draw_ui(edit art.ui, s)
    art

# Det man kan välja på skärmen. Än finns inga knappar.
type Wish: nothing

# Orden uppe till vänster, och en spak och en knapp för den som spelar med fingrarna.
define words_on(g: Game, s: Screen) -> Part<Wish>:
    many = length(g.lanterns)
    says = if length(g.lit) < many then "Tända lyktor: {length(g.lit)} av {many}" else "Alla lyktor är tända!"
    screen([pinned(top_left, panel([words(says)]))] + thumb_parts(g.walk.steering, s))
```

## 5. Spara

Spelet är ett enda värde, `Game`, så det finns inget att räkna upp. Det sparas varje gång en
lykta tänds, och öppnas när spelet börjar. R börjar om.

```orion
define new_game() -> Game:
    empty = Game{hour: 12, town: [], walk: new_walk([], start), lanterns: [], lit: []}
    choose load_game("Lyktorna/spel", empty, []):
        ok(kept) then kept
        error(_why) then empty

define step(before: Game, s: Screen) -> Game:
    edit g = before
    g.walk = walked(before.walk, s)
    if pressed(s, "r"):
        g.lit = []
        g.walk = new_walk(g.town, start)
    loop l in g.lanterns:
        if not has(g.lit, l.path) and distance(l.at, me(g.walk).at) < 1.5: g.lit = append(g.lit, l.path)
    if g.lit is not before.lit:
        choose save_game("Lyktorna/spel", g):
            ok(_done) then _ = 0
            error(why) then print_line(why)
    g
```

Tänd en lykta, stäng fönstret och starta igen: den lyser, och du står där du stod.

## 6. En färdig fil

```sh
orbit package lyktorna.or
```

Allt som går att göra på din dator hamnar i `dist`: en zip för Windows med en enda `.exe`,
en app för Mac, ett arkiv för Linux, och en sida för webben som öppnas med ett dubbelklick och kan sparas som en app på en telefon. Modellen, ljudet och
världen ligger i filen. Ingen behöver ha Orion för att spela.

Lägg en bild som heter `icon.png`, 256 gånger 256 punkter, bredvid spelet, så blir den spelets ikon.

## 7. Och sedan?

| Om du vill ha | så läs |
|---|---|
| menyer, knappar och inställningar | [`ui`](../orbs/ui/README.md) |
| egna regler: ett staket, ett annat tak | [`rules`](../orbs/rules/README.md) |
| kullar, stränder och skogar | [`terrain`](../orbs/terrain/README.md) |
| murar som går sönder | [`fracture`](../orbs/fracture/README.md) |
| eld, rök och damm | [`vfx`](../orbs/vfx/README.md) |
| folk som ser, minns och hjälper till | [`mind`](../orbs/mind/README.md) |
| att bära, kasta och klättra | [`hero`](../orbs/hero/README.md) |
| språket, ord för ord | [Orions syntax](SYNTAX.sv.md) |
