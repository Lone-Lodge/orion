# merge

Joins what two people did to the same scene, thing by thing.

```orion
both = merge_text(before, ours, theirs)
print_line("{both.clashes} left to choose")
write_file("scenes/start.scene", both.text)
```

A merge line by line, as git does it, stops when two people each have put a new thing last in a scene. Here a
file is what stands at its left edge, with what is indented under each, and the names say which is which:

- one moves a house and another paints it: it is moved and painted;
- both put new things in: they are all there, first ours and then theirs;
- one takes away what the other left alone: it is gone;
- both gave the same word of the same thing another value, or one took away what the other changed: that is a clash.
  Both are left in the file between `<<<<<<<` and `>>>>>>>`, and nothing else is marked.

It is for `.scene` and `.ui` files, and other text where indentation says what belongs to what. A project that
`orbit new` made says `*.scene merge=orion` in its `.gitattributes`, and `orbit` tells git what that means the first
time something is built, in the project's own `.git/config`. On a computer where that has not been done git does as it always did.
Things that a scene has twice by the same name are taken in the order they stand.
