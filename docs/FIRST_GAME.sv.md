# Gör ditt första spel

Från en tom mapp till ett färdigt spel att ge bort: en liten stad i skymningen, en figur
som går i den, och lyktor att tända. Allt som behövs står på den här sidan, och koden till hela
spelet är under 50 rader.

Du behöver Orion på datorn. Hur man bygger det står i [README](../README.md#build): en rad i
en terminal. Kommandot heter sedan `dist/orbit.exe` i Orions mapp, även på Mac och Linux. Här
skrivs det bara `orbit`.

```sh
orbit new lyktorna
cd lyktorna
```

Då finns en mapp med ett tomt spel. Två filer i den är viktiga: `scenes/start.scene` är världen, och
`lyktorna.or` är det som händer i den. (I mappen `ui` kommer det som står på skärmen, längre fram.) Töm båda, så skriver vi dem från början.

**Så läser du.** Varje steg har något att lägga till i de två filerna. Finns det redan något
med samma namn där, så byt ut det mot det nya. Var i filen det står spelar ingen roll,
men `use` ska stå överst.

## 1. En värld av linjer

![En mur, en stig och ett hus](first_game/1.jpg)

Det här är världen, `scenes/start.scene`:

```start.scene
# Spara den här filen medan spelet går, så ändras världen.

thing himmel:
    sky.hour = 17.3

thing utsikt:
    at = (0, 16, 34)
    looks_at = (0, 0, 0)

thing mark:
    at = (0, -2, 0)
    form = box((60, 4, 60))
    paint = (0.15, 0.24, 0.05)

thing hav:
    at = (0, -2.6, 0)
    form = box((2000, 4, 2000))
    paint = (0.02, 0.1, 0.14)
    coat = (rough: 0.25)

thing mur:
    line = (kind: "wall", points: [(-14, 0, 2), (-12, 0, 12), (0, 0, 15), (12, 0, 11), (15, 0, 0)])

thing stig:
    line = (kind: "road", points: [(0, 0, 24), (0, 0, 8), (-3, 0, -2), (2, 0, -14)])

thing hus:
    line = (kind: "house", points: [(4, 0, 2), (10, 0, 1)])
```

En `thing` är en sak, och under den står vad den har. `sky.hour` är klockan. En `line` är en rad
punkter, där det första talet är åt höger, det andra uppåt och det tredje mot dig, i meter.

Och det här är hela spelet än så länge, `lyktorna.or`:

```orion
use engine  # ett fönster, världen, en meny och allt som ett spel behöver
use town    # gör murar, vägar och hus av linjerna
```

Starta det, och låt det vara igång:

```sh
orbit run           # i ett fönster
orbit run --page    # eller på en sida i webbläsaren
```

Första gången tar det en stund, och spelet blir snabbare när det har varit igång ett tag. Sedan
följer det du sparar: världen på ett ögonblick, och koden efter några sekunder.
Står det något fel i koden så går spelet vidare som det var, och terminalen säger vad och på
vilken rad.

**Prova nu.** Ändra `sky.hour` till 9 och spara. Flytta en punkt i muren. Lägg till
`thing torn:` med en egen `line` av slaget `"house"` och två punkter. Stigen får en port där den går
genom muren, och husets dörr hamnar mot stigen: det sköter reglerna.

## 2. En figur man styr

![Figuren står på stigen utanför porten](first_game/2.jpg)

```orion
use character (walks)  # den som går, och vad som är fast under den
```

I världen får marken veta att den går att stå på, och så kommer figuren:

```start.scene
thing mark:
    at = (0, -2, 0)
    form = box((60, 4, 60))
    paint = (0.15, 0.24, 0.05)
    solid = true

thing vandraren:
    at = (0, 0, 21)
    walks = true
    player = 1
```

`walks` och `solid` är **komponenter**: något en sak kan ha. De kommer med `character`, och det gör också
den kod som ser till att den som har `walks` går. Så hänger allt ihop: en sak har komponenter, och för
varje komponent finns det kod som gör något med alla som har den.

Gå med W A S D eller pilarna, spring med skift, hoppa med mellanslag och se dig om genom att
dra med musen. En handkontroll fungerar också. Hoppa mot muren och fortsätt framåt, så klättrar figuren.

## 3. En egen modell, och en egen regel

![Lyktan vid porten är tänd](first_game/3.jpg)

Rita en lykta i [Blender](https://www.blender.org), ungefär en halv meter hög, och spara den
i en mapp som heter `models` bredvid spelet: *File, Export, glTF 2.0*, formatet *glTF Binary (.glb)*, namnet
`lantern.glb`. Vill du vänta med det finns en färdig i [`examples/first`](../examples/first/models).

Lägg till några lyktor i världen. En `template` är en mall, och `lantern porten:` är en sak gjord av den:

```start.scene
lantern porten:
    at = (1.3, 0, 18)
lantern dorren:
    at = (7, 0, -3)
lantern udden:
    at = (-12, 0, -12)
lantern muren:
    at = (-9, 0, 9)

template lantern:
    model = "lantern"
    size = (1.5, 1.5, 1.5)
    paint = (0.1, 0.1, 0.12)    # mörk tills den tänds
    lantern = 8                 # hur långt den lyser, i meter
    lit = false
```

`lantern` och `lit` finns inte än. De är spelets egna komponenter, så dem hittar vi på själva i `lyktorna.or`:

```orion
use world

component lantern: f32
component lit: truth

# Något som händer en lykta.
event Lighted: to: Id

# Den som går kommer nära en lykta som är släckt.
system comes_near(at, _walks, lanterns: all(at, lantern, lit), edit world):
    loop l in near(lanterns, at, 1.5) where not l.lit: send(edit world, Lighted{to: l.id})

system is_lit(_it: Lighted, edit lit, edit paint):
    lit = true
    paint = vec3(1, 1, 1)

system shines(at, lantern, lit) -> list of Lamp:
    if lit then [Lamp{at: add(at, vec3(0, 1, 0)), reach: lantern, colour: vec3(3, 1.6, 0.5)}] else []
```

Ett **system** är en regel. Inom parentesen står vad den gäller, och den körs för varje sak som har allt det:

- `comes_near` körs för den som har `at` och `walks`, sextio gånger i sekunden. Den ser alla lyktor, och skickar
  en händelse till dem som är närmare än 1,5 meter. `_walks` med streck betyder: den ska ha det, men vi läser det inte.
- `is_lit` körs när händelsen `Lighted` kommer, för den lykta den skickades till. `edit` är det den får ändra.
- `shines` svarar med det som ska synas: en lampa för varje tänd lykta.

Ingen behöver säga till systemen att köra, eller i vilken ordning. Det räcker att de finns.

## 4. Ett eget ljud, och ord på skärmen

Spela in något kort och spara det som `chime.wav` bredvid spelet, eller ta det i
[`examples/first`](../examples/first). Det hörs när en lykta tänds, därifrån där den står.

```orion
use sound (recorded, recording_in)

define chime() -> Sound: recorded(recording_in(embed "chime.wav"))

system is_lit(_it: Lighted, at, edit lit, edit paint, edit world):
    lit = true
    paint = vec3(1, 1, 1)
    send(edit world, PlaySound{sound: chime(), at: some(at), loud: 3})
```

Det som står på skärmen har en egen fil, precis som världen. Gör filen `lanterns.ui` i mappen `ui`, och skriv i den:

```lanterns.ui
# Orden uppe till vänster.
panel lanterns:
    at = top_left
    words:
        says = "Tända lyktor: {count(all(lit), (l): l.lit)} av {length(all(lit))}"
    words:
        hidden = any(all(lit), (l): not l.lit)
        says = "Alla lyktor är tända!"
```

En `panel` med två rader ord, uppe till vänster. `all(lit)` är alla saker som har `lit`, alltså lyktorna, och `count`
räknar dem som är tända. Det som är `hidden` syns inte. Filen behöver inte nämnas någonstans: den är med för att den
ligger där, och orden ändras av sig själva när en lykta tänds. En knapp skrivs likadant, som `button` med `says` och
den händelse den skickar, `sends`. Ska spelet också gå att spela
på en telefon skriver du `steering:` och under den `touch = true` i `game.config`. Då kommer en spak och en knapp
för fingrarna av sig själva.

## 5. Spara

```orion
kept_as = "Lyktorna"
menu_words = swedish()
```

Mer är det inte. Spelet sparas medan man spelar och när man lämnar det, och går vidare där man var nästa gång.
Tänd en lykta, stäng fönstret och starta igen: den lyser, och du står där du stod. *Börja om* finns i
menyn, som nu är på svenska.

## 6. En färdig fil

```sh
orbit package
```

Allt som går att göra på din dator hamnar i `dist`: en zip för Windows med en enda `.exe`,
en app för Mac, ett arkiv för Linux, och en sida för webben som öppnas med ett dubbelklick och kan sparas som en app på en telefon. Modellen, ljudet och
världen ligger i filen. Ingen behöver ha Orion för att spela.

Lägg en bild som heter `icon.png`, 256 gånger 256 punkter, bredvid spelet, så blir den spelets ikon.

## 7. Och sedan?

Blir spelet större så dela upp det. Lägg allt om lyktorna i `lanterns.or` bredvid, och skriv `use lanterns` i `lyktorna.or`.
Tar du bort den raden är lyktorna borta ur spelet, med orden i `ui/lanterns.ui`, och inget annat går sönder. Så byggs också ett stort spel:
en fil för varje del. [Motorns sida](ENGINE.md) berättar hur delarna pratar med varandra.

| Om du vill ha | så läs |
|---|---|
| att trycka på en sak i spelet, flytta den och få det sparat | F1 medan det går: [`editor`](../orbs/editor/docs/editor.md) |
| menyer, knappar och annat på skärmen | [`ui`](../orbs/ui/docs/ui.md) |
| fler hus, murar, vägar och torg | [`town`](../kits/town/README.md) |
| egna regler: ett staket, ett annat tak | [`rules`](../orbs/building/docs/rules.md) |
| kullar, stränder och skogar | [`terrain`](../orbs/terrain/docs/terrain.md) |
| murar som går sönder | [`fracture`](../orbs/physics/docs/fracture.md) |
| eld, rök och damm | [`vfx`](../orbs/effects/docs/vfx.md) |
| folk som ser, minns och hjälper till | [`mind`](../orbs/ai/docs/mind.md) |
| en klocka, en vinst och en förlust | [`examples/ten_coins`](../examples/ten_coins) |
| att bära och kasta, eller se med figurens ögon | [`adventure`](../orbs/character/docs/adventure.md) |
| språket, ord för ord | [Orions syntax](SYNTAX.sv.md) |
