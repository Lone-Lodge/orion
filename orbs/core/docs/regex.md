# regex

Look for a pattern in a text, take out its parts, and put something else there.

```orion
regex_test("gr(ay|ey)", "50 shades of grey")                      # true
if let some(day) = regex_find("(\\d+)-(\\d+)-(\\d+)", "on 2026-12-30"):
    print_line(day.whole)                                            # 2026-12-30
    print_line("{day.parts}")                                        # ["2026", "12", "30"]
regex_replace("(\\w+)@(\\w+)", "ann@home", "$2: $1")                  # home: ann
regex_replace_by("\\d+", "3 apples", (found): "{(found.whole as number) * 2}")
regex_split(", *", "a,b,  c")                                    # ["a", "b", "c"]
```

| Function | Answers |
|---|---|
| `regex_test(pattern, text)` | is it in there? |
| `regex_find(pattern, text)` | the first, as `maybe RegexFound` |
| `regex_all(pattern, text)` | every one, as `list of RegexFound` |
| `regex_first(pattern, text)` | where the first begins, or -1 |
| `regex_replace(pattern, text, to)` | the text with each one changed; `$1` in `to` is the first group, `$0` the whole |
| `regex_replace_by(pattern, text, by)` | the same, with a function that is given each `RegexFound` |
| `regex_split(pattern, text)` | what stands between them |
| `regex_valid(pattern)`, `regex_why(pattern)` | can it be read, and if not, what is wrong with it |

A `RegexFound` has `whole`, `parts` (one text for each group), `from` and `upto`, counted in letters
as `part` and `length` do.

## What a pattern may hold

Letters, `.` (any but a line break), `[a-z0-9_]` and `[^...]`, `\d \w \s` and their opposites
`\D \W \S`, `\b` at the edge of a word, `^` and `$`, groups `(..)` and `(?:..)`, `a|b`, and
`* + ? {2} {2,} {2,4}`, each also with a `?` after it for as few as possible.

## Good to know

- The time grows with the length of the text and never more: no pattern can make it stand still, as
  `(a+)+b` does in many others. For that reason there is no `\1` inside a pattern, and no look ahead.
- A broken pattern in `regex_test` and the others stops the program and says what is wrong. Ask
  `regex_why` first about a pattern that somebody has written while the program runs.
- In an Orion text a backslash is written `\\`, and a `{` as `\{`.
