# orion_fmt

One layout for all Orion code, shared by `orbit fmt` and the language server's
`textDocument/formatting` - the editor's format key. One entry point:

```orion
fmt_normalize(source)
```

## The layout

- Four spaces for each block, whatever the file used before.
- One space around operators and after `,` and `:`, none inside brackets:
  `f(x: number, y = 2) -> number:`, `xs[i]`, `point{x: 1}`, `-x + 1`.
- One blank line around a declaration that takes more than a line, never two
  blank lines, none where a block begins.
- A comment after code stands two spaces from it, and comments on lines that
  follow each other start in the same column.
- What is inside brackets stands one step in, and a line that goes on from a
  heading (`define`, `if`, `loop`) two steps, so that it is not read as the block.
- The `else` of `x = if a then b`, on a line of its own, stands one step in.

Line breaks stay where they were put: a long line is not broken, and a list on
five lines is not joined. The words are never changed, nor is what a comment or
a text says. A file with `\r\n` keeps it.

## Watch out for

Orion reads blocks from indentation, so a formatter can change what a program
means. This one lexes its own answer and compares: the same tokens in the same
order, and every line on the same side of the lines it is nested under. If
anything differs, and for a file that cannot be read (a text or a bracket that is
never closed, a line further out than its block and further in than the one
around it), it only takes away tabs, spaces at line ends and extra blank lines.
