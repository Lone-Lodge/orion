# controls

What programs and tools show, ready made from the parts of [`ui`](../ui/README.md): each is a function from the program's own
data to a `Part`, and what is pressed comes back as the program's own words. What games show is in [`widgets`](../widgets/README.md).

```orion
data_table(g.ui, "people", [heading("Name"), heading("Age", wide: 80, right: true)], length(g.people),
    (r: number, c: number) -> Part<Wish>: cell_of(g, r, c), (c: number) -> Wish: sort(c), (r: number) -> Wish: pick(r),
    sorted: g.sorted, down: g.down, chosen: g.chosen)
```

The program sorts its list, and the table shows by which column. Only the rows that are seen are made, and on a narrow window it
is scrolled sideways.

| | |
|---|---|
| many things | `data_table` with `heading`, `tree_view` with `Twig` |
| where one is | `page_row` `crumbs` `stages` |
| what is said | `dialog` `note_box` `tag` `tag_with_cross` `labelled` `empty_box` `skeleton` |

`orbit run tests/page/parts.or` shows them all.

It does not let one drag the edge of a column, and it draws no charts.
