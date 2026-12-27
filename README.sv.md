# Orion

[In English](README.md)

Ett litet språk med indenteringsstruktur som kompilerar till LLVM IR och vidare
till en binär. Ingen null, inga undantag, ingen skräpsamlare: varje värde
räknar vilka som håller i det och ges tillbaka när ingen gör det. Kompilatorn är skriven i Orion och kompilerar sig själv.

```python
define main() -> number:
    name = "world"
    print_line("hello {name}")
    0
```

**[Fältguiden](https://lone-lodge.github.io/orion/)** - hela språket på en sida,
på tio minuter, de flesta exempel körbara i webbläsaren.
**[Biblioteket](https://lone-lodge.github.io/orion/reference.html)** - varje orb
och varje funktion den exporterar, genererad ur källan så den inte kan glida.
Bägge ligger också som vanlig HTML i [docs/](docs/): öppna filen, ingen server
och inget nät behövs. Guiderna är på engelska; **[Syntaxen](docs/SYNTAX.sv.md)**
är uppslagsverket på svenska, och **[Gör ditt första spel](docs/FIRST_GAME.sv.md)**
visar vägen från en tom mapp till ett färdigt spel.

## Bygg

Du behöver `clang`, och `bash` (Git Bash på Windows). Inget annat för att bygga och
använda Orion. Lsp- och wasm-grindarna och lekplatsen vill också ha `node`, och
dokumentationsgrinden `python`.

```sh
bash tools/bootstrap.sh
```

Från en tom utcheckning till en fungerande verktygskedja: den incheckade fröIR:en
bygger en första kompilator, den kompilatorn bygger om sig själv till en
fixpunkt, `orbit` byggs, och röktestsviten körs.

```sh
orbit run hello.or      # kompilera, länka, kör
orbit build hello.or    # lämnar ./hello bredvid källan
orbit new mittspel      # ett tomt spel; med `3d` eller `2d` efter finns någon att styra
cd mittspel && orbit run
```

Ingen projektfil, ingen utdatasökväg att namnge, ingen clang-rad att skriva.

## Kontrollera

```sh
bash tools/gates.sh              # alla grindar, några åt gången
bash tools/gates.sh negative lsp # bara de vars namn innehåller ett ord
```

De som är värda att kunna vid namn:

| grind | vad den bevisar |
|---|---|
| `tools/seed_check.sh` | det incheckade fröet bygger fortfarande kompilatorn, så en färsk klon kan starta upp |
| `tools/test.sh` | röktestsviten, ett drag per program |
| `tools/project_test.sh` | grindarna som behöver ett projekt: det deterministiska certifikatet, orb-synlighet |
| `tools/negative_test.sh` | program som måste *avvisas*, med rätt meddelande |
| `tools/combo_test.sh` | varje par av drag använt tillsammans |
| `tools/demos_smoke.sh` | demoprogrammen går fortfarande |
| `tools/docs_check.sh` | varje kodexempel i fältguiden kompilerar |
| `tools/wasm_conformance.sh` | röktesterna svarar likadant på en webbsida |
| `tools/lsp_test.sh` | editorservern svarar som en editor frågar |
| `tools/count_test.sh` | varje värde ges tillbaka, och inget medan det används |
| `tools/compile_bench.sh` | hur snabbt kompilatorn går |
| `tools/health.or` | gates, fart, minne och öppna fel som CSV |
| `tools/health_ci.py` | samma från en CI-körning, för Windows och macOS |
| `tools/compare.py` | samma små program i Orion, C, Rust, Go, Java, JavaScript och Python |
| `tools/runtime_bench.sh` | hur snabb koden den skickar ut är |

CI kör samma fil på Linux, Windows och macOS, från en utcheckning utan en enda binär
på disk, för hand från Actions-fliken och vid varje pull request. Första gången
den kördes hittade den elva riktiga fel: Windows-API:er utan vakt i runtimen,
MSVC-flaggor till macOS-länkaren, ett gammalt frö, och fem grindar som lärde ut
ord språket pensionerat. Nio av elva failade på författarens egen maskin också.
Så mycket är en grind ingen kör värd.

## WebAssembly

```sh
dist/orbit.exe web prog.or     # prog.wasm, och orion_host.js bredvid
```

Det är samma kompilator och samma runtime som ett vanligt program, byggt för
webbläsaren med clang och `wasm-ld`. Sidan ger det som programmets
`external define`-rader ber om från sin egen JavaScript, anropar `main` och filens
`public`-funktioner, och lämnar resten till `orionHost` i `orion_host.js`.
`tests/page/wasm_demo` visar det första och `docs/playground.js` det andra. Ett
`int` eller ett helt `number` går över som en BigInt, ett reellt som ett tal.

Det en sida inte har (nätverk, processer, uppgifter som väntar) nekas med namn vid
bygget. `node tools/playground.js` serverar fältguiden med exemplen körbara i
webbläsaren.

## Karta

```
orbs/       biblioteken, och kompilatorn själv (lex, parse, ir, emit)
kits/       saker ett spel kan välja: `use` hittar dem som en orb
runtime/    C-runtimen som den utsända koden länkar mot
vendor/     tredjeparts-C som en orb länkar mot: sqlite, whisper.cpp
tools/      bootstrap, testriggar, mätningar, LSP:n, orbit, lekplatsen
tests/      röktestsviten, de negativa, och grindarna som behöver ett projekt
examples/   Orion Showcase, spelet i guiden och ten_coins, ett spel i en fil
docs/       fältguiden, biblioteket, syntaxen, hur man portar Orion
```

## Läge

v0.1. Självvärdande, grön på Linux, Windows och macOS. Samma källa sänder ut
samma IR på båda värdarna.

Kända luckor:

- **`x = append(x, v)` kopierar** när kompilatorn inte kan bevisa att `x` ägs
  ensamt. Det vanliga `edit x = []`-bygget i en loop är bevisat och lägger till
  på plats; en lista som har alias, sparas eller fångas förblir en kopia.
- **Fleranvända effekter är experimentella.** Engångs (`perform` / `handle` /
  `resume`) är den kärna som stöds och fungerar överallt. `ask` / `resume_with`
  går bara på Windows-fibrer; annars svarar `resumable_ok()` 0 och `ask` vägrar
  i stället för att låtsas.
- **Interaktiv terminalindata** fungerar på Windows och genom en pipe överallt.
  På en POSIX-TTY svarar `orion_console_readline` med ingenting.

## Licens

Apache 2.0. Copyright 2026 Lone Lodge. Se [LICENSE](LICENSE) och
[NOTICE](NOTICE).
