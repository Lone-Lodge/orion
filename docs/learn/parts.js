// How the menu is laid out: parts, groups with their signs (signs.js), and the orbs of each. One that
// stands nowhere comes under "More", so a new orb is found before anybody has placed it.
// `first-game` is no orb but a guide, docs/FIRST_GAME.sv.md.
export const PARTS = [
  ['Engine', 'Pictures, sound and matter', [
    ['Start', 'play', 'first-game engine play scene window settings loading camera steer input'],
    ['Picture', 'light', 'render vfx material lamps heaven glass trail marks detail stream patchwork texels gpu shader'],
    ['In the plane', 'grid', 'flat tiles shine'],
    ['On the screen', 'panel-left', 'ui controls widgets typeface language overture'],
    ['Matter', 'mesh', 'physics soft cloth fracture pile'],
    ['Sound', 'audio', 'sound tune voice clatter thunder tinker'],
    ['Files', 'image-asset', 'assets glb png jpg ogg bvh'],
  ]],
  ['World', 'Land, weather and what is built', [
    ['Land', 'terrain', 'terrain relief clay cave sculpt vista roam'],
    ['Water', 'water', 'water sea'],
    ['Weather', 'world', 'weather climate seasons scenery skydial'],
    ['Plants', 'moss', 'flora turf woodland garden vine thrive'],
    ['Building', 'build', 'craft shape rules handwork mason joins dress scaffold firm ways mini'],
  ]],
  ['Figures', 'Bodies, movement and minds', [
    ['Bodies', 'character', 'mannequin face hair flesh folk extras puppet'],
    ['Movement', 'path-tool', 'motion hero mimic ride travel grip'],
    ['Minds', 'visible', 'mind brain path throng nearby'],
  ]],
  ['Game', 'What makes it a game', [
    ['Play', 'orb', 'world adventure ability inventory quest dialogue film photo mods'],
    ['Together', 'scene', 'players wire meet steam discord viewers share outside'],
    ['Trying it', 'success', 'tester tally fault'],
  ]],
  ['Tools', 'The editor, and what measures', [
    ['Editor', 'settings', 'editor library brush coating samples toolbelt signs miniature icons acre nursery helper inspect bridge'],
    ['Measuring', 'dials', 'dial palette devtools meter cost blame flaws log'],
    ['Speed', 'time', 'soon aside pending'],
  ]],
  ['Language', 'What every program has', [
    ['Values', 'code', 'core text list iter num math rand option result dict time regex'],
    ['Data', 'save', 'save config json file mirror sqlite encoding compress'],
    ['The net', 'world', 'net http app tls qr'],
    ['Programs', 'console', 'os async assert watch ship mic whisper'],
  ]],
].map(([name, says, groups]) => ({ name, says, groups: groups.map(([title, sign, orbs]) => [title, sign, orbs.split(' ')]) }));
