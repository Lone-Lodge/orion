# dialogue

Talks in a text. The one who writes says what suits when; which line is said is found out of
what the game knows, so there is no tree to keep in one's head.

## Try it without a window

Save this as `check.or` and run `orbit run check.or`.

```orion
use dialogue

define main() -> number:
    choose read_talks("talk rut:\n    line hello:\n        says = [\"Hello\"]\n"):
        error(why) then:
            print_line(why)
            return 1
        ok(book) then:
            edit t = new_talks()
            knows = (_n: text) -> number: 0
            _ = begin_talk(edit t, book, "rut", knows)
            require talk_fact(t, "rut.hello", 0) is 1
            _ = next_said(edit t, book, knows)
    0
```

Keep one `Talks` value across conversations. Finish the pages with `next_said` before
calling `answer_talk` with the answer's full name, such as `hello.help`. Apply each
result's `adds` and `tells` before moving on. A cycle needs a way in and a way out.
Use `opens = true` to allow a destination line as a starting point.

## In a game

```
# island.talks
talk rut:
    who = "Rut"
    face = "rut.png"                # a word for the game: a picture, an icon
    line hello:
        once = true
        says = ["The lighthouse has been dark for three nights.", "I am too old for the stairs."]
        answer help:
            says = ["I will light it"]
            adds = {"promised": 1}  # what the game writes down
            to = ["plan"]
        answer torch:
            says = ["I have a torch"]
            needs = {"torch": 1}    # shut until it is so, and `hint` tells why
            hint = "You have no torch"
        answer leave:
            says = ["Not tonight"]  # without `to` the talk ends
    line plan:                      # somebody goes `to` it, so no talk begins with it
        says = ["Oil, a wick and the lens."]
        tells = ["show the map"]    # words for the game to act on
    line thanks:
        needs = {"lighthouse.done": 1}
        weight = 2
        says = ["Look how far it reaches."]
```

Of the lines that suit, the one with the highest `weight` is said, then the one that asks for
most, then the one said least. An answer that does not suit is shown shut if it has a `hint`, else
not at all. In
`to` the first that suits is taken. `does` is for the one who shows it: a movement, a voice.

```orion
knows = (name: text) -> number: known(g, name)
news = begin_talk(edit g.talks, book, "rut", knows)
choose said_now(g.talks, book, knows):
    some(it) then ...               # it.who, it.says, it.more, it.answers: `talk` in `widgets` shows them
    none then ...                   # nobody talks
news = next_said(edit g.talks, book, knows)
news = answer_talk(edit g.talks, book, "hello.help", knows)
```

`news.adds` and `news.tells` are what the game does something with. `end_talk` walks away.

- **What was said is a fact.** `talk_fact(talks, "rut.hello", other)` is how many times, and the
  same for an answer, `rut.hello.help`.
- **One question for everything:**
  `quest_fact(g.quests, name, talk_fact(g.talks, name, count_goods(g.bag, name) + mine))` lets talks,
  quests and bags ask about each other, and none of the three knows of the others.
- `says` may be the name of a line in `language` instead: `say_named(l, it.says)`. `talk_lines` lists
  everything that is said, for a translator or a voice.
- `talk_faults` finds answers that lead nowhere and lines nobody can reach; `read_talks` asks it.
  `talk_asks` and `talk_adds` are for a test, as in `quest`.

## Windowless example

Use the full line and answer name when answering. The returned news contains
changes for the game to apply. An unavailable answer produces empty news.

<!-- game-parts-example -->

```orion
use dialogue

define main() -> number:
    choose read_talks("talk rut:\n    line hello:\n        says = [\"Hi\"]\n        answer help:\n            says = [\"Help\"]"):
        error(why) then:
            print_line(why)
            return 1
        ok(book) then:
            edit talks = new_talks()
            knows = (name: text) -> number: 0
            _ = begin_talk(edit talks, book, "rut", knows)
            _ = answer_talk(edit talks, book, "hello.help", knows)
            print_line(talk_fact(talks, "rut.hello.help", 0))
    0
```
