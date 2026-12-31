# orion_lsp

A Language Server for Orion, written in Orion.

Its diagnostics come from THE COMPILER, never from a second model of the
grammar. A server with its own idea of the language drifts, and an editor
confidently underlining correct code is worse than no editor support at all.

## What it serves

Diagnostics, document symbols for the outline,
go-to-definition, hover, and declaration-based completion: every `fn`, `type`,
`effect` and `const` in the document and in the orbs it can see, plus the
keywords. Formatting is `orion_fmt`, the same as `orbit fmt`.

Find all references and rename are `orion_names`, over every `.or` file in the
open folders (not `dist`, `target` or hidden ones) and the orbs. A rename that is
not sure to be right is refused with the reason.

A quick fix is made from what the error says (`did you mean ..?`, a name that must be
`edit`, one nobody reads). While a call is written, its declaration is shown.

Completion does not filter by what would type-check at the cursor, because the
compiler does not expose scope-aware types. That limit is stated in the
completion section rather than implied by a confident-looking list.

## What is wrong, while one writes

At each key the file is read by the compiler's own parser (`misread_in` in `orion_parse`), so a bracket left
open is told in a few milliseconds. The rest is asked of the compiler, and the server goes on answering meanwhile.

In a project it is `orbit check --open=build/open` that is asked: about the whole program, with the open
files as the editor has them. Its compiler stays, so a large game takes half a minute the first time and then about
half a second. Mistakes in files that are not open are told too. A file that no project has, or that its program does
not use, is compiled by itself.

## Watch out for

Protocol framing is `Content-Length: N\r\n\r\n<json>` over stdin/stdout, so
stdout is RESERVED for protocol traffic. Logging goes to stderr. One stray
`print_line` and the editor sees a malformed message.
