# orion_ast_to_ir

Lowering: the AST in, typed IR (`orion_ir`) out. The compiler's largest stage
at 8000 lines, and the one that does most of the thinking.

Names resolve here, types are checked here, and the desugarings run here as
ordered AST passes - const folding, `defer`, lambda lift - before the tree is
shaped into IR.

Diagnostics carry a source line, and a reported error stops output downstream:
a stage that produced a module after reporting an error would hand clang
something nobody had checked.

## Watch out for

`number` is settled here (`num_pass`), as whole or real, once per binding for
the whole program. A function is compiled once, so one call with a real makes
its parameter real and every whole list handed to it is built as reals. The scan
and the rewrite must therefore reach the same places: one that only the scan
reaches is read as reals and never built so.

`dist/orion.exe file.or out.ll orbs --reals` says which function made what real, first cause first:
`1 gathered makes num:1:v:light_picture:width real` is the parameter `width` of `light_picture`
(`v` a name, `f` a field, `r` an answer, `e` the items of a list). `round 2: 1271 functions` is how many
were gone through again for it: a function goes again only when something it asked about is learnt.
