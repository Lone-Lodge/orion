# Orions syntax

Varje ord och form som språket har, på en sida. Fältguiden
(`docs/index.html`) lär ut språket; den här filen är uppslagsverket.


```python
public define update(edit items: list of number):
    loop i in 0 until length(items):
        if items[i] is not 0:
            items[i] = items[i] * 2

define alive(hp: number) -> truth:
    hp > 0

define spawn(at: point, health = 100) -> enemy:
    example spawn(origin).hp is 100
    enemy{position: at, hp: health}

define greet_all(scores: table of number):
    loop name, points in scores:
        print_line("{name}: {points}")
```

## Typer

| ord | betyder |
|---|---|
| `number` | tal. `/` riktig division, `//` golv. Kompilatorn väljer i64 eller f64 |
| `truth` | `true` / `false`. Skrivs ut som orden. `has`, `contains`, `includes` svarar med dem |
| `text` | Unicode-text. **Räknas i tecken**: `length`, `part` och `index_of` går på tecken, `bytes_count` / `byte_at` / `bytes_part` på bytes |
| `table of T` | nyckel-värde. `{"name": "Ada"}`, läses `t[k]`. Nycklarna är texter. Bar `table` vägrar `t[k]` |
| `table of T by K` | samma med andra nycklar: `table of Hero by HeroId`, `table of text by number` |
| `list of T` | `list of enemy`, `list of number`. Skrivs även `[T]` |
| `maybe T` | ett värde eller inget: `some(v)` / `none` |
| `result T`, `result T or E` | lyckades eller fel: `ok(v)` / `error(msg)`, där felet är en text eller ett `E` |

`maybe` och `result` bor i `orbs/core` och finns i varje program utan `use`. De tar aldrig ett
namn ifrån dig: en egen enum, en egen variant eller en egen funktion vid samma namn vinner alltid.
`dag = if känd then dag else return error("nej")`: den ena vägen ger ett värde, den andra lämnar funktionen.
`find(namn) or error("finns inte")` gör en `maybe` till ett `result`. `?` lämnar bara vidare det som funktionen själv kan svara med.

Ett fel är en text, om inget annat sägs. `-> result Item or BuyError` säger precis vilka fel som kan komma, och då måste en
`choose` ha en rad för varje:

```python
type BuyError: too_poor(number), sold_out

define buy(edit b: Bag, what: text) -> result number or BuyError:
    cost = price(what)?                              # samma sorts fel går rakt vidare
    if b.gold < cost: return error(too_poor(cost - b.gold))
    b.gold -= cost
    ok(b.gold)

choose buy(edit b, "sword"):
    ok(left) then print_line("{left} kvar")
    error(too_poor(n)) then print_line("{n} för lite")
    error(sold_out) then print_line("slut")
```

`?` i en funktion med ett annat fel lägger det i det fall som är till för det, `type TripError: no_road, shop(BuyError)`,
och i en med bara `result T` blir det en text. Efter `as` betyder `or` som annars vad som ska gälla i stället.

`find(namn) or "ingen"` ger det som finns i en `maybe` eller en `result`, annars det som står efter `or`. Det räknas ut bara
när det behövs, och flera i rad frågas i tur och ordning: `mitt(x) or ditt(x) or 0`.
`if let some(hjälte) = find(namn): läk(edit hjälte)` gör något bara när det finns en, och tar ut den. Skriv det i stället för
ett `choose` där den andra grenen inte gör något. `else` går bra efter, och det går lika bra med `ok(v)`, `error(varför)` och egna val.

Funktionerna över dem (`is_some`, `unwrap_or`, `err_msg`) finns också utan `use`, i `core`.

En tables **element är dess nyckel**. `table of T` säger vad värdena är, precis som
`list of T` säger vad elementen är. En **bar `table` vägrar `t[k]`**: den gissade `text`,
så att läsa ett tal ur en gav programmet en pekare byggd av talet. `loop k in t:` ger nycklarna, `loop k, v in t:` ger båda,
`contains(t, k)` frågar efter nyckeln. Från en nyckel når du värdet, från ett värde når du inte nyckeln.
Utan utskriven typ gäller de första värdena: `edit t = {"a": 1}` tar bara tal, och
`edit t: table = {"a": 1}` tar vad som helst.
En table vars värden verkligen skiljer sig vägrar också, och hänvisar till
`get_int` / `get_map` / `get_list`. Det är kompilatorns egen AST, inte vanlig kod.

**En nyckel som saknas stoppar programmet**, precis som ett index utanför en lista: `t[k]`,
`get(t, k)`, `get_int`, `get_map` och `get_list` hittar aldrig på ett värde. Fråga `has(t, k)` först, eller säg vad som gäller i stället
med `t[k] or 0`. Det går likadant med en lista: `xs[9] or 0`. I en tabell med sanningar är `t[k] or x` ett vanligt `or`; där heter det `get_or(t, k, false)`.
Är det något annat som ligger där än det läses som, stannar programmet och säger vad det är, vad det läses som och på vilken rad.

En text är tecken, inte bytes. `length("räksmörgås")` är 10, `bytes_count` är 13, och
`part(s, index_of(s, "ö"), index_of(s, "ö") + 1)` ger `"ö"`. Det var byte överallt förut,
och då komponerade de tre inte: `part` kunde skära en bokstav mitt itu.

**Nyckeln är en text om inget annat sägs.** `table of T by K` säger vad den är i stället: `number`, `truth`, ett val, en
`new number`, eller ett par eller en egen typ av sådana. `t[(x, y)] = 3` läses med ett annat `(x, y)` med samma tal.
`loop k in t` och `keys(t)` ger nyckeln som det den är, så `k + 1` går med talnycklar. `{1: "a"}` har tal som nycklar och
`{"1": "a"}` texter, och den ena tas aldrig för den andra: fel sorts nyckel är ett fel när man bygger.
En egen generisk funktion skriver `given item, key (t: table of item by key, k: key)`. I en fil eller i JSON är nycklar alltid texter.

`loop c in "räka":` ger ett tecken i taget, var och ett som en `text`.

En text över flera rader står mellan `"""`. Den börjar på raden efter, och det som den avslutande raden är
indragen med tas bort från varje rad. Hål och `\n` fungerar som vanligt, och `"` behöver inget `\`:

```python
letter = """
    Hej "{name}",
      du har {n} mynt.
    """
```

`\u{1F600}` är tecknet med det numret.

Bytes är `list of number`. Ingen egen typ - `bytes_of(t)` ger en vanlig lista.
Men **`byte_at`, `bytes_count` och `part` läser en `text` direkt**, för en text redan ÄR den
packade formen. `bytes_of` behövs bara när du vill `loop`a eller `append`a - och den kopierar
varje byte till en åtta byte stor plats, så en megabyte från disk blir åtta i minnet.

Typnamn är skiftlägeskänsliga, och du får använda både versaler och gemener. Skriv typen
med samma stavning när du använder den. I spel brukar en egen typ börja med versal:

```python
type player: name: text, hp: number     # produkt
type tile: empty, wall, loot            # val
type command: add(text, number), quit   # val som bär värden
type button: label: text, press: function(number) -> text   # en funktion som fält
```

- Ett fält kan ha ett förval: `type player: name: text, hp: number = 100`. Då räcker `player{name: "Ada"}`.
  Förvalet får läsa konstanter och anropa funktioner, och räknas ut för varje ny post. Ett fält utan förval
  måste skrivas ut. I en fil som läses `as player` skrivs alla fält ut utom de som är `maybe`.
- `player{name, hp}` är `player{name: name, hp: hp}`.
- `player{..p, hp: 60}` är en ny `player` med alla fält ur `p` utom de som skrivs ut.
- `p.hp = 60` och `p.at.x += 1` ändrar ett fält i det `edit`-namn du håller: `p` blir ett nytt
  värde med det fältet ändrat, och en kopia du tog innan är som den var.
- `p.xs[i] = v` och `p.xs = append(p.xs, v)` ändrar listan i fältet på plats, utan att kopiera den.
- Detsamma gäller hur djupt som helst: `xs[i].x = v`, `m[a][b] += v`, `p.xs[i].at.x = v` och
  `grow(edit xs[i])`. Namnet längst ut ska vara `edit`. Högersidan får inte ändra ett namn som
  platsen läser: `xs[i].x = next(edit i)` vägras.
- En variant byggs som `command.add("x", 2)`, eller `add("x", 2)`, och läses i `choose`:
  `add(name, n) then ...`. Ett bart namn betyder din egen variant före en funktion med samma
  namn. I en orb gäller orbens egna namn: den ser aldrig programmets varianter.
- `function(number) -> text` är typen för en funktion som tar ett tal och svarar med text.
- En lambda får sina typer av det den lämnas till: `keep(words, (w): length(w) > 3)`. Skriv typen
  där inget säger den: `f = (w: text): w`.
- Det som en post, en tabell eller ett anrop svarar med kan anropas direkt: `fs[i](x)`, `adder(1)(x)`.
  Skriv alltid ut vad den svarar.

Generiskt med `given`, krav med `requires`. En capability är bara en record av funktioner:

```python
type order: less: function
define largest given item requires order (items: list of item) -> item:
    less = order.less
    edit best = items[0]
    loop x in items:
        if less(best, x):
            best = x
    best
```

Anropet skickar recorden som named argument: `largest(xs, order: order{less: (a, b): a < b})`.
Dictionary-passing syns i koden, ingen dold resolution.

## En stavning per sak

Den vänstra är den enda som finns. Den högra vägras, och felet säger vad man skriver i stället.

| skrivs | inte |
|---|---|
| `is` / `is not` | `==` / `!=` |
| `xs[i]` | `at(xs, i)` |
| `0 until n` / `1 to n` | `0..<n` / `1..=n` |
| `loop` | `for` |
| `edit` | `mut` |
| `define` | `fn` |
| `function(number) -> text` (typen) / `(n): n + 1` | `fn(number)` / `function(n): n + 1` |
| `SPEED = 3` | `const SPEED = 3` |
| `table of T` / `list of T` | `table<T>` / `list<T>` |
| `type Door: open, shut` | `type Door: open \| shut` |
| `arguments` | `arguments()` |
| `public` | `pub` |
| `choose` … `then` | `match` … `->` |
| `some` / `none` / `ok` / `error` | `Some` / `None` / `Ok` / `Err` |
| `maybe T` / `result T` | `Option<T>` / `Result<T>` |
| `collect` | `yield` |
| `length` | `len` |
| `truth` / `text` / `table` | `bool` / `Text` / `Map` |
| `part` | `slice` |
| `slot_get_number` | `slot_get_int` |
| `x as text` | `to_text(x)` |
| `length(t)` (tecken) | `characters(t)` |
| `as number` / `to_whole` / `to_real` | `as int` / `as float` |

## Funktioner

- `define` definierar. `public` exponerar ur orben. Utan = privat.
- Returtyp inferreras för privata, valfri på publika som kontrakt.
- Named arguments och default-värden: `spawn(at: origin, health: 50)`, `health = 100`.
  Utan utskriven typ är parametern vad dess värde är: `loud = 1.0` tar tal med decimaler, `who = ""` text.
- Anonym funktion utan ord framför: `(n): n + k`. `each(xs, (n): n * 2)`. Behöver den flera rader står de
  indragna under `(n):`, och parentesen stängs på den sista raden eller på raden efter.
- `x.f()` betyder `f(x)`.
- `uses` säger vad en publik funktion rör: `public define save(w: world) uses files:`.
  Capabilities: `console`, `files`, `net`, `clock`, `random`. Privata och `main` inferreras.
  Ingen klausul = ren beräkning. Kompilatorn håller det.
- `example` under signaturen körs av bygget: `example clamp(15, 0, 10) is 10`.
- `define test_guld(h: Hero, pris: number): require pay(h, pris).gold >= 0` är en regel: `orbit test` hittar på hundra
  hjältar och priser, och visar det enklaste som den faller på. Utan parametrar är det ett vanligt test.

## Muterbarhet

Allt oföränderligt som standard. `edit` markerar det som får ändras: `edit x = 0`.

En parameter med `edit` ändrar anroparens värde, och anropet säger det också:

```python
define bump(edit xs: list of number, by = 1):
    xs[0] = xs[0] + by

edit hits = [0, 7]
bump(edit hits)                         # hits är nu [1, 7]
```

- Efter `edit` i ett anrop står ett namn som självt är `edit`, eller ett fält i ett: `f(edit p.xs)`.
- Att ge en lista ett nytt namn kopierar inte dess innehåll. Namnen delar innehållet tills någon ändrar listan.
- Ändrar du en delad lista kopieras innehållet en gång; den andra listan behåller sina värden.
  Äger namnet listan självt kan kompilatorn ändra den på plats utan kopia.
- Svarar funktionen också med något skrivs det ut: `define pop(edit xs: list of text) -> text:`.
- Utan `edit` går det inte att skriva i en parameter. Ändra en kopia: `edit mine = xs`.
- Högersidan räknas ut före platsen den sparas i: efter `p.last = grow(edit p)` finns det `grow`
  ändrade kvar i `p`. Så också `xs = append(xs, f(edit xs))`, `xs[0] = f(edit xs)` och `n += f(edit n)`.
- `n = f(edit n)` går inte, för svaret skriver över ändringen, och inte `g(n, f(edit n))`, där
  det inte syns vilket `n` som menas. Ta svaret i ett eget namn först.
- En funktion med `edit` är ett värde som andra, `system: function(edit World)`, och anropas `system(edit w)`.
  `defer` kan inte ta `edit`.

Argument till ett anrop räknas från vänster till höger. Hela argumenten räknas ut innan
funktionen körs:

```python
define say(word: text) -> text:
    print_line(word)
    word

define pair(first: text, second: text) -> text: "{first}{second}"

print_line(pair(say("först"), say("sedan")))  # skriver först, sedan och förstsedan
```

Värde-semantik i språket; kompilatorn muterar unikt ägda värden in-place.

## Kontrollflöde

- `if cond: … else: …` eller `if cond then a else b`. Allt är ett uttryck.
- `loop:` (oändlig, `break`), `loop x in xs:`, `loop i, x in xs:` (plats, värde).
  Samma två former över en `table`.
- `loop while hp > 0:` går så länge svaret är ja.
- `0 to n` till och med, `0 until n` fram till. `0 until n by 3` tar vart tredje, och `n to 0 by -1` går nedåt.
  Bråk går också: `0 to 1 by 0.1` tar elva varv och slutar på 1.
- `loop (name, hp) in pairs:` tar isär ett par, `loop i, (name, hp) in pairs:` ger platsen också.
- `collect` samlar ur en loop, `where` filtrerar. `ys = loop x in xs:` håller listan, och en
  funktion som slutar med en samlande loop svarar med den.
- `loop parallel i in 0 until n:` kör varven på flera trådar, så många som datorn har
  kärnor. En webbsida har en tråd och kör dem i tur och ordning, med samma svar.
  Vad varven skriver ut kommer i den ordning de hinner. Ett varv skriver bara sin egen plats, `out[i] = ...`,
  och läser bara `out[i]` och `length(out)` ur en lista som loopen skriver; behövs de gamla
  värdena, skriv `before = out` före loopen. Ett varv kan ha en egen sträcka: `loop i in varv * k until (varv + 1) * k:` skriver `out[i]`. Allt annat som når utanför varvet vägras,
  också när det är en funktion som varvet anropar som skriver.
  `continue` hoppar över ett varv, `by 2` tar vartannat, och `break` går inte.
- `choose x:` med `pattern then body`-armar. `then:` går lika bra. `true` och `false` är mönster som andra.
  `1 | 2 then` och `ball(r) | box(r) then` tar flera, `1 to 9 then` och `1 until 10 then` ett spann, och
  `n if n > 50 then` frågar en sak till. Ett värde får stå inne i ett mönster: `wolf(3) then`,
  `some(1 to 9) then`, `bear(_, "Bo") then`, `some(op(plus)) then`. `choose (a, b):` tar flera värden på en gång:
  `(some(x), none) then`, `(up, 1 to 9) then`, `(_, true) then`. Saknas ett fall vägras programmet, och felet säger vilket.
- En lista tas isär i ett mönster: `[] then`, `["go", way] then`, `[first, ..rest] then`. `[]` och `[first, ..rest]`
  tar tillsammans varje lista. `loop let [first, ..rest] = left:` går också. I ett fall också: `some([x]) then`.
- På en rad står komma mellan fallen: `choose way: up then down, down then up`.
- `u, v = v, u` byter plats: hela högersidan läses först. `edit a, b = pair` tar isär i namn som får ändras.
- En rad fortsätter på nästa inom parenteser och efter en operator (`+`, `and`, `is` …).
- Kedjor av `each`/`keep`/`collect` fuserar - inga mellanlistor.

## Fel

Fel är data. Inga exceptions, inget try/catch, inga dolda hopp.
`try risky()` packar upp och skickar felet uppåt. Hantera med `choose`.

**Inget faller bort tyst.** Kompilatorn vägrar det som ser glömt ut:

- Ett svar som ingen tar emot. `save(w)` där `save` svarar med något skrivs `_ = save(w)` när
  svaret inte spelar någon roll. Det gäller också en funktion utan `->`, om den slutar i ett värde.
- Ett namn eller en parameter som aldrig läses. Heter det `_något` är det meningen.
- En rad som bara är ett värde: `x is 5` där `x = 5` var tänkt.

- En fil som inte går att läsa. `read_file(p)` svarar `ok(texten)` eller `error(varför)`, och
  `read_file(p) or ""` säger att det inte spelar någon roll. `write_file(p, s)` svarar 1 när allt skrevs och 0 annars.

Ett stopp när programmet kör (index utanför, nyckel som saknas, delat med noll, tal som inte
ryms) säger fil, rad och kolumn. Det gäller `/`, `//` och `%` på varje `number`. Bara `f32` delar som grafikkortet
gör, så att `1 / 0` är oändligt där. `sqrt` av ett tal under noll och `ln(0)` vägras när talet går att se vid bygget;
räknas det fram ger de `nan` och `-inf`, för en avrundning strax under noll ska inte stoppa ett spel. `clamp(x, lo, hi)`
svarar `lo` när gränserna korsas, som `clamp(i, 0, length(xs) - 1)` gör för en tom lista. Skrivna åt fel håll,
`clamp(x, 10, 0)`, vägras de vid bygget.

`part(xs, from, to)` är förlåtande med flit: det som ligger utanför är inte med, så att `part(xs, 1, length(xs))` går bra
på en tom lista. Gränser som är utskrivna och bakvända vägras.

**Är stoppet säkert vägras programmet redan när det byggs.** Kompilatorn följer det som koden
själv säger, i en lista som står utskriven, ett `if`, en loops gränser och ett `require`:

```
xs = [1, 2, 3]
xs[5]                                     # finns inte
loop i in 0 to length(xs): use(xs[i])     # ett varv för långt, `until` stannar rätt
if not has(t, "bo"): use(t["bo"])         # nyckeln saknas, det står på samma rad
half_root(-4)                             # half_root börjar med `require n >= 0`
```

Det den inte kan avgöra prövas när programmet kör, som förut. `require false` går bra att
skriva där ingen ska kunna hamna.

Med ordet `proven` före `define` måste den kunna avgöra allt. Då bygger programmet bara om
funktionen aldrig kan stoppa:

```
proven define largest_of(xs: list of number) -> number:
    require length(xs) > 0                 # det här får den som anropar se till
    edit best = xs[0]
    loop x in xs:
        if x > best:
            best = x
    best
```

Säger inget att ett index, en nyckel, en division eller en summa håller, står det i felet vad som
saknas: `ask first, i < length(..)`. Det gäller också allt som funktionen anropar. Löftet rör inte
minne som tar slut, för djup rekursion eller en loop utan slut.

## Typer med villkor

En typ kan säga vilka värden den tar. Efter det behöver ingen fråga igen:

```python
type Month = 1 to 12                                # hela tal
type Share = 0.0 to 1.0                             # med decimaler
type Name = text where length(value) > 0            # `value` är värdet
type Summer = Month where value >= 6 and value <= 8

type Hero: name: Name, born: Month, luck: Share = 0.5

proven define after(m: Month) -> Month:
    if m is 12 then 1 else m + 1
```

- Frågan ställs där ett värde får typen: när en funktion får det eller svarar med det, när ett namn
  med typen skrivs, när ett fält skrivs och vid `x as Month`. Annars är det ett vanligt tal, en vanlig text.
- `after(13)` byggs inte, och felet säger vad en `Month` är. Det som inte
  kan avgöras då prövas när programmet kör. I en `proven` måste det kunna avgöras.
- `x as maybe Month` och `x as result Month` stoppar inte: det som inte håller är `none` eller ett fel. Samma
  sak när en hel post läses, `text as result Hero`.
- `maybe Month` går bra. I en lista, en tabell eller ett val skrivs den vanliga typen, eller ett villkor för det
  hela: `type Hand = list of number where length(value) <= 5`.

### Tal som inte kan blandas

`type HeroId = new number` är ett helt tal för sig, som i Go och Ada. Det kostar inget, och inget annat tal tas för det:

```python
type HeroId = new number
type MonsterId = new number

define hit(h: HeroId, m: MonsterId) -> text: "{h} hits {m}"

hero: HeroId = 1                    # ett tal som skrivs ut är det man menar
monster = (3 + 4) as MonsterId      # ett annat görs om med `as`
print_line(hit(hero, monster))      # hit(monster, hero) byggs inte
print_line("{(hero as number + 1) as HeroId}")
```

`is`, `<`, `sorted`, listor, tabeller, poster och filer går som för tal. Räkna gör man med `as number`.
Är det något annat än ett helt tal, skriv en typ med ett fält: `type Length: metres: f32`.

## Kontrakt, effekter, determinism

- `require` - prövas där det står. `ensure` - prövas när blocket det står i lämnas, på
  varje väg ut: `ensure r > 0` högst upp gäller värdet `r` har när funktionen svarar.
  Kan kompilatorn bevisa löftet prövas det inte när programmet kör, och kostar inget. Bryts
  det säkert på någon väg ut byggs programmet inte. Går det inte att avgöra prövas det som förut.
- `defer expr` - kör vid utträde (LIFO). Namnen betyder det de betyder där `defer` står;
  värdet läses när uttrycket körs.
- `measure "find paths":` - tar tid på raderna under, i en inspelning som panelen, terminalen och
  ui.perfetto.dev läser. Mätningen slutar på varje väg ut. Raderna hör till blocket runt om, så ett
  namn som görs i dem finns kvar efteråt. Utan inspelning kostar den nästan ingenting. Se `log`.
- `effect` / `handle` / `perform` / `resume` - ersätter exceptions, async och generatorer:

```python
effect log:
    msg: (line: text) -> text           # vad man kan be om

handle log.msg(line: text) -> text:     # vem som svarar
    print_line(line)
    resume("ok")                        # tillbaka till den som bad

define work() -> text:
    perform log.msg("starting")         # "ok"
```

- `public effect log:` når andra filer: de ber med `perform log.msg(..)`, och vilken fil som helst i programmet får ha `handle`.
- `resume(v)` går tillbaka till den som bad. En rad efter den skulle aldrig köras och vägras: skriv den
  före, eller med `defer`.
- Uppgifter: `t = spawn(load, "karta.txt", 2)` sätter igång vilken funktion som helst med det den tar, och `await(t)` ger svaret,
  en gång. `yield_now` och `run_all` låter de andra gå. En timer är en uppgift:
  `every(200, tick)`, `after(1000, f)`. Ingen update-loop matar dem. På en webbsida går en uppgift från början till slut när någon väntar på den.
- `deterministic` - ren och reproducerbar, bit-exakt: fixed-point för bråktal.

## Builtins (ingen `use`)

- Samlingar: `length`, `append`, `xs[i]`, `part`, `each`, `keep`, `combine`, `get`/`set`/`has`.
- Ordning: `sorted(xs)` för tal och texter, `sort_by_key(players, (p): p.hp)` efter något hos var och en, `sort_by(players, (a, b): a.hp < b.hp)` för allt annat,
  `max_by(players, (p): p.hp)` och `min_by`.
- Ta bort och sätta in: `pop(edit xs)` tar bort den sista och svarar med den, `none` när listan är tom (`loop let some(x) = pop(edit xs):`), `xs = remove_at(xs, i)`, `xs = insert_at(xs, i, v)`, `t = map_remove(t, k)`. Att ta bort sker på plats, utan kopia.
- En tabell gås igenom i den ordning nycklarna kom. En som tas bort och läggs till igen kommer sist.
- `read_line()` svarar med nästa rad som någon skriver, `some(rad)`, eller `none` när det är slut. På en sida alltid `none`.
- `contains(x, y)` - text: delsträng. table: nyckeln. Lista: finns värdet där?
- `lookup(t, k)` ger `some(värdet)` under nyckeln eller `none`: `lookup(priser, "te") or 0`.
- `find_where(xs, (x): x > 5)` ger `some(det första)` eller `none`.
- `has(t, k)` frågar en table efter en nyckel och `has(xs, v)` en lista efter ett värde.
  `get_or(t, k, d)` och `get_or(xs, i, d)` ger `d` när nyckeln eller platsen inte finns.
- `is` jämför det som finns inuti: två listor, tabeller eller egna typer är lika när alla delar är
  det. Bara det som håller en funktion, och en bar `table`, vägras.
- Allt utom funktioner kan skrivas ut, och ser ut som det skrivs i ett program:
  `"{[1, 2]}"` är `[1, 2]`, `"{p}"` är `Point{x: 1, name: "a"}`.
- Utskrift: `print`, `print_line`, interpolation `"{uttryck}"`. Efter ett kolon står hur värdet formas:
  `"{x:.2}"` två decimaler, `"{x:8}"` minst åtta tecken brett (tal till höger, annat till vänster),
  `"{x:<8}"`, `"{x:>8}"` och `"{x:^8}"` väljer sida, `"{m:02}"` nollor före. `"{x:8.2}"` är båda.
- Tal: `abs` `min` `max` `clamp` `floor` `ceil` `round` `sqrt` `sin` `cos` … **en** uppsättning.
  Det fanns en `f*`-familj bredvid (`fmin`, `fabs`, …) med identiska kroppar; `number` gör den överflödig.
  Svaret följer anropet: `min(3, 5)` är ett heltal även om någon annan skriver `min(0.5, 1)`.
  Detsamma gäller en egen funktion som bara räknar med det den får, utan `/`, namn eller loop.
- `+` lägger ihop två tal, två texter eller två listor. `"5" + 3` vägras: skriv `"5" + (3 as text)`, eller `"{x}{y}"`.
- Ett långt tal får ha mellanrum för ögat: `1_000_000`.
- Ett helt tal går från -9223372036854775808 till 9223372036854775807. Blir en summa, skillnad
  eller produkt större stoppar programmet och säger var. Ska räkningen gå runt, som i en hash,
  skrivs det ut: `wrapped(h * 31 + c)` gäller de `+`, `-` och `*` som står inom parentesen,
  inte dem i en funktion som anropas där. `u8`, `u16`, `u32` och `i8` … går alltid runt vid sin
  egen bredd, och `<<` flyttar bitar.
- Står en `u8` bredvid ett `number` blir svaret `number`: `70000 + b` är 70200. Bara ett tal
  som skrivs ut och får plats tar den andras typ, så `b + 100` går runt. Ett namn som bara
  börjat som en `u8` tar inte emot ett större tal: skriv `edit d: number = b`.
- `number` är vardagstalet, med 64 bitar. `f32` är ett tal med 32, för mycket data och för
  grafikkort. Med en `f32`, ett helt tal eller ett skrivet tal blir svaret `f32`; med en
  `number` som har decimaler blir det `number`. Ett `number` som läggs i en `f32` avrundas till
  ungefär sju siffror utan att det sägs till, för annars stod `as f32` överallt i ett spel. Ett
  helt tal som syns i koden och inte får plats vägras: `16777217` blir `16777216` i en `f32`, så
  skriv `number`, eller `16777217 as f32` när det räcker med nästan. Runda tal som `1000000000000` går. Räkna id-nummer, pengar
  och klockslag i `number`. Jämförs en `f32` med något sker det i 32
  bitar, så `x is 0.1` stämmer om `x: f32 = 0.1`.
- `round` går till närmaste heltal, och en halva bort från noll: `round(2.5)` är 3,
  `round(-2.5)` är -3.
- `shader_of(f)` gör en vanlig funktion till en shader för grafikkortet, och svarar med den
  som en `text` som orben `gpu` tar emot: `look(shader_of(place), shader_of(paint))`. Det
  kortet inte kan (texter, tabeller, nya listor, utskrift, rekursion) vägras när programmet
  byggs. Hur de skrivs står i `orbs/gpu/docs/shader.md`.
- Konvertering. **Ett `as` byter TYP, en funktion väljer REPRESENTATION:**
  `x as text`, `"7" as number`, `x as u8`. `to_whole(x)` / `to_real(x)` när du måste
  bestämma helt eller reellt själv. `int` och `float` går inte att skriva - kompilatorn
  väljer maskinen, och `as int` / `as float` / `to_text(x)` säger vad du ska skriva i stället.
- `"12x" as number` stoppar programmet, för hela texten måste vara ett tal. Fråga `is_number(t)`
  först när texten kommer utifrån. Ett helt tal med fler än 15 siffror, som ett id, läses med `as i64`, som har dem alla.
  Samma sak gäller JSON: `json_read(t)` svarar med `result`,
  och `json_whole(json_in(j, "ålder"), 0)` med talet där, eller 0 när där står något annat.
- `all_choices(Colour)` svarar med en lista av allt en egen enum kan vara, i ordning:
  `loop c in all_choices(Colour):`. Håller någon av dem ett värde vägras det.
- `edit guld = 5` överst i en fil är något som filen minns så länge programmet går:
  `edit hjältar: list of Hero = []`. Filens funktioner läser och ändrar det som vilket namn som
  helst, `guld += 1`, `hjälte.hp = 3`, `f(edit guld)`. Det första värdet räknas ut när någon läser
  det första gången. Programmets andra filer läser det med namnet och ändrar det med filens namn
  framför, `staden.guld = 7`. Fel stavning och fel typ stoppas när programmet byggs, och under
  `orbit run` finns värdet kvar när koden ändras. En parallell loop får läsa det men inte ändra det.
- `slot_get("mus", d)` svarar med det som lagts i sloten, eller med `d` när den är tom.
- Program: `arguments` (en `list of text`, ett värde - inte ett anrop).
- Test: `assert(villkor)`. Etiketten är valfri.

## Data som databas, inte objektgraf

Program-state är platta rader av värden med id:n. Värde-semantiken gör pekargrafer omöjliga.
Spel kallar det ECS, affärssystem kallar det relationer. `world`-orben håller ordning på det:

```python
type Game: who: World, at: Column<Vec3>, speed: Column<Vec3>

id = create(edit g.who)                 # ett id betyder aldrig någon annan, inte ens när platsen återanvänds
put(edit g.at, g.who, id, vec3(0, 10, 0))
update_with(edit g.at, g.speed, g.who, (at: Vec3, speed: Vec3) -> Vec3: add(at, scale(speed, dt)))
```

Ett system går över alla som har delarna, på alla kärnor, och svaret är detsamma varje gång.
Kroppar som faller, krockar och staplas ligger i en likadan kolumn, och lederna mellan dem
i en till: `physics`-orben, som också har murar och hus som går sönder. Människor och djur som går,
springer och faller ligger i `motion`. Vad de kan göra med varandra, som att tända, blöta, bedöva
och läka, skrivs som regler i en text: `combat`. Figurer som ser, minns, hittar vägen och själva räknar ut
av reglerna vad som hjälper ligger i `ai`, med små neurala nät som lär sig medan spelet går och folkmassor
på tusentals. Där finns också `tester`, som spelar tusentals världar utan bild och säger om det du hoppas på håller.
Spel i planet ritas med `2d`, ljus och mark också. Flaggor, segel, mantlar, gelé, plåt som bucklas och lera som
tar avtryck finns i `cloth`. Hår, muskler under huden och ansikten som ser, känner och pratar finns i `people`, med
rösten från `sound`. `math` smälter ihop klumpar till en slät form, och `terrain` har berg som formas för hand och hela land.
Flera spelare i samma värld går genom `multiplayer`: var och en skickar bara vad händerna gör.

En lista av en egen typ med bara tal, `truth` och enkla enum i ligger tätt, post efter post,
i samma ordning som en C-struct. Den kan lämnas till ett grafikkort som den är. Ett varv
som bara räknar, `loop i in 0 until length(xs):` med `xs[i]`, tar flera poster åt gången.
Små funktioner över sådana poster kostar inget: `add(at, scale(speed, dt))` tar inget eget minne.

`int` finns kvar på ett ställe där det är **rätt**: `external define` mot C. Där beskriver
ordet en främmande ABI, och den tar en int oavsett vad Orion tycker.

## Data i egna filer

Inställningar och scener skrivs som Orion-text utan kod i (`data`-orben), och prövas mot en typ:

```python
type Lamp: at: Vec3, model: text, reach: f32

lamp = embed "lamp.config" as Lamp                  # läses, prövas och packas när programmet byggs
choose config_from("lamp.config") as result Lamp:   # läses när programmet kör
    ok(lamp) then hang(lamp)
    error(why) then print_line(why)                 # `lamp.config:3:8 - ...`
```

`embed "bark.jpg"` lägger filens innehåll i programmet, som en text. `embed beside "bark.jpg"` gör det inte:
filen läggs i mappen `beside` bredvid det som byggs, och svaret är sökvägen dit. Programmet blir litet och startar
fort, och hämtar filen med `want` i `assets` när den behövs. Det går lika till i ett program som i en sida.

Orben `data` läser också en typ åt andra hållet: `fields_of(monster)` ger namn, typ och värde för varje fält, och
`change_at(edit game, "monsters[3].hp", "40")` ändrar ett av dem. Kompilatorn skriver vägen in i de typer som någon
frågar om, och inget för de andra.

`text as result T` läser också JSON: `choose (read_file("save.json") or "") as result Save:`, och `write_json(värde)` skriver
vilket värde som helst så. Ett objekt får säga mer än typen frågar efter, `null` är `none` och `"red"` är valet `red`.
Ett fält som texten inte säger får sitt standardvärde ur typen (`hp: number = 100`), så en äldre sparfil går att läsa.

`text as result T` läser både text och det som `pack(värde)` ger. En fil kan ha mallar och saker
i saker (`template lamp:`, `lamp by_door:`, `change`, `remove`); `world`-orben ställer dem i en
`world` och ändrar dem medan spelet går. Formen står i `orbs/data/docs/config.md`.

## Komponenter, händelser och system

Fyra ord i kanten av en fil, för spel och allt annat som är många saker som gör något samtidigt:

```orion
use world

component life: f32                         # något en sak kan ha
event Hurt: to: Id, much: f32               # något som händer. Med `to` hörs det bara av den saken
singleton Score: fallen: number = 0         # något det finns ett av, med startvärden

system hurt(it: Hurt, edit life, me, edit score: Score, edit world):
    life -= it.much
    if life <= 0:
        score.fallen += 1
        destroy(edit world, me)
```

Ett system körs för varje sak som har det som står inom parentesen, och ser bara det:

| | |
|---|---|
| `life` `edit life` `maybe life` `_life` | läser, ändrar, finns kanske, måste finnas men läses inte |
| `me` `now` | vilken sak det är, och tiden: `now.seconds` `now.clock` `now.step` |
| `score: Score` | en `singleton`, med `edit` för att ändra |
| `it: Hurt` | händelsen: systemet körs när den skickas |
| `foes: all(at, life)` | alla som har dessa: `rows_in(foes)`, `near(foes, at, 12)` |
| `edit world` | `send(edit world, Hurt{...})` `spawn(edit world, Entity{...})` `destroy(edit world, me)` `add_components(edit world, me, Entity{...})` |

Efter parentesen kan det stå `every 0.5 seconds`, `when life changes`, `when life is added`, `when life is removed`, `after other`, `on server`, eller `-> list of Copies` och liknande för
det som bara visar något. Efter en komponents typ kan det stå `only owner` eller `only server`.

`data` är en sort som det finns många av i filer, som svärd och fiender:

```orion
data Sword:
    harm: f32 = 10
    model: text
    burns: maybe f32

component wields: Sword                     # i scenen: wields = "fire"
```

De står i `.data`-filer bredvid programmet, och ändras medan det går: `sword fire like plain:` är `plain`, utom det som står under.
Ett system får svärdet självt av `wields`, och alla av `swords: all(Sword)`: `swords["fire"].harm`. Mer i
[`data_files`](../orbs/world/docs/data_files.md).

Det som står på skärmen skrivs i egna filer, som `ui/score.ui` bredvid spelet. De är med för att de ligger där:

```
panel score:
    at = top_left
    words:
        says = "Fällda: {score.fallen}"
    button:
        says = "Igen"
        sends = Began           # händelsen `event Began`
        hidden = score.fallen < 10
```

Där läses alla `singleton` med liten bokstav, `now`, `view` och `all(life, at)`. `each = item in bag.items` ger en för varje, och
`template buys like button:` är en del att använda igen. Alla delar står i [`orbs/ui/docs/ui.md`](../orbs/ui/docs/ui.md).

Programmet får typen `Game`, ett vanligt värde med allt i, och `new_game()`, `step(edit g)`, `spawn_now(edit g, Entity{...})`,
`entity_now(g, id)` och `enable(edit g, "poison", false)`. Ett spel med `use engine` har inget `main` och behöver inget av det.
Ordningen och resten står i [ENGINE.md](ENGINE.md).

## Moduler

`orb` = modul. En ensam `.or` kör utan projektfil.

**Orbar som andra har gjort.** `orbit add https://github.com/x/weblib` hämtar en, och frågar först vad
den får nå på datorn. Svaret står i projektets `Orbit.toml`, så att alla som bygger det får samma:

```toml
[allow]
weblib = "net"
```

| ord | vad det släpper fram |
|---|---|
| `files` | läser och skriver på disken |
| `net` | skickar och hämtar över nätet |
| `programs` | startar andra program |
| `computer` | miljön, registret, mikrofonen, urklippet och andra fönster |
| `native` | egen C-kod, som ingen kan se in i: då når den allt |

Orben säger själv vad den behöver i sin `Orb.toml`, `uses = "net"`. Kompilatorn följer allt den anropar, också
genom Orions egna orbar, och når den mer än den fått blir det inget program, bara ett fel med rad. `orbit update`
frågar igen när en ny version vill ha mer, och behåller den gamla tills du sagt ja.
Det stoppar inte en orb som är långsam eller som gör illa det spelet självt ger den.

**Flera filer i ett projekt.** Ligger det en `Orbit.toml` bredvid programmet eller en mapp upp
så hämtar `use heroes` filen `heroes.or` bredvid programmet. Det andra filer får använda märks
`public`. Det projektet kallar något går före det en orb kallar likadant, och en fil får inte
heta som en orb.

**`use` behövs sällan.** När ett funktionsanrop eller ett typnamn saknar en lokal träff
hämtas det automatiskt om exakt en orb som går att hitta exporterar namnet. Till exempel
kan `vec3(1, 2, 3)` hitta `vec3` utan `use math`. Ett funktionsnamn som skickas som ett
värde, till exempel `button{press: jump}`, hämtar ingen orb: skriv `use` för den, om filen
inte redan använder den.

Om två orbar exporterar samma namn gissar Orion inte. Säg vilken med `use world (Scene)`.
Listan säger bara vem som menas. Annat ur `world` hittas som om den inte fanns.

Ett anrop i ett **interpolationshål** räknas. Lexern ger en enda strängtoken för
`"{min(3, 7)}"`, så hålets namn syntes inte förut: samma rad med och utan hål gav två
olika svar på om funktionen fanns.

Reglerna, i ordning: det du själv deklarerar vinner, sedan det du själv importerar,
sedan auto-import. Auto-import gäller funktionsnamn bara i **anropsposition**; en lokal
variabel som heter `first` hämtar ingenting. Kärnorden `some` / `none` / `ok` / `error`
hämtas aldrig heller. Sökvägen har två halvor: **nära** är det projektet deklarerat
plus verktygskedjan och katalogerna runt entryn, **fjärran** är `orbit`s svep över hela
arbetsytan som får `namn = "*"` att lösa sig var det än ligger. Båda går att `use`:a; bara
de nära hämtas åt dig.

**Namnen är orbens egna.** Två orbar får ha var sin funktion, typ, variant eller konstant med
samma namn, och en orb ser aldrig programmets. Menar du en av två utifrån säger du vilken:
`use world (Scene)`, eller, när samma fil behöver båda, `world.Scene` och `stage.Scene` där
typen står: `a: world.Scene`, `stage.Scene{...}`, `world.load(...)`, `world.WIDTH`. Det kräver `use` av
orben. Ett värde som heter som orben går före.

Kvar för `use`: svara på **vilken** av två orbar som exporterar samma namn.
folio från 6 till 2, orions egna orbar och verktyg
från 70 till 1 - `use net` i `setup_stub`, för `local_port` finns i mer än en orb.

En toppnivå-binding ÄR en konstant, och får räknas ut av dem som står före: `area = width * 11`. `define main():` är startpunkten. Fel går via
`result`/effekter. Svarar `main` med ett tal, `define main() -> number:`, är det exit-koden.
`define main(words: list of text):` får orden som programmet startades med, som `arguments`: det första är programmet självt.

---


# Regler vi håller

1. **Ytan säger hela ordet.** Inga förkortningar, inget CPU-tänk. Verb, inte kryptik.
2. **En stavning per sak.** Två stavningar är sämre än vilken som helst av dem ensam:
   läsaren måste kunna båda och kan aldrig lita på att den ena betyder något särskilt.
   En omdöpning är inte klar förrän korpusen är omskriven.
3. **Docs kan inte ljuga.** `example`-rader körs av bygget, fältguidens exempel kompileras
   av `docs_check`, referenssidan genereras ur `orbs/`.
4. **Tyst fel är det värsta utfallet.** Hellre ett kompileringsfel som säger vad man ska
   skriva i stället, än ett svar som råkar bli fel.
5. **Fel är data.** Inga exceptions, ingen panic, inga dolda hopp.
6. **Värde-semantik.** Inga pekargrafer, inget delas i smyg. Kompilatorn äger layouten.

---

Omskrivningsverktyget för en stavningsmigration: `tools/migrate/respell.py`.
Det maskar varje rad i kod / sträng / kommentar innan det rör något, och interpolation räknas som kod.
