# Building checklist

- [x] Edit buildings by picking and dragging, rotate, resize walls and roofs, undo and reload.
- [ ] Extend hall and tower joins to cut roof valleys and remove hidden wall faces.
- [ ] Adapt doors, windows, arches, supports and decorations to all neighbours.
- [ ] Fences, stairs, rails, chimneys and balconies.
- [ ] Material and style choices.
- [x] Raise and lower terrain, sample slopes for construction and expose a fixed shoreline.
- [ ] Adjustable water, continuous cliff paths, bridges and smoother retaining walls.
- [ ] Vegetation brushes, ivy and wildlife.
- [ ] Dynamic daylight, night, fog, seasons and original sound.
- [ ] Contextual handles, wall point editing, multiselect and snapping.
- [ ] Multiple autosaved glades and backups.
- [ ] Photo mode, free camera and filters.
- [ ] Later themes and mods.

## Engine adoption at 49c75601

- Craft dabs sample a brush sweep every 0.25 m. Pile tests rays against elevated
  pitched halls. Flora grows the spruce belt beyond the editable shore.
- Keep the single garden history until Craft handles can replace both building
  and terrain gestures without nesting undo stacks. Use Pile riders and supports
  when storeys and projecting balconies become editable.
- Evaluate Town wings, stairs and rails together with Terrain land_rules for
  bridges. Those rules expect a Terrain world. The small height grid currently
  controls both the mesh triangles and the exact terrain height under a stroke.
