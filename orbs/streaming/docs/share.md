# share

A picture or a clip of the game goes where the one who plays wants it. On a phone it is the phone's own
sharing, with TikTok, Discord and whatever else is there. Elsewhere it is saved as a file.

```orion
sharing = share_picture("The island", "castle", png_of(s.width, s.height, screen_pixels()), "My castle")

choose how_shared(sharing):
    shared then tell("Shared")
    saved then tell("Saved in {shared_place()}")
    not_shared then tell("Not this time")
    not_yet then wait_more()
```

- **No account and no key.** The game never knows where it went.
- **Call it when something is pressed**: a browser shares nothing that nobody has asked for.
- **A clip** is filmed with its sound: `begin_clip(30)`, and `share_clip("jump")` when it is enough.
  It is a page that films, mp4 where the browser can and else webm. `begin_clip` is false in a program.
- **A program** saves among the player's pictures, in a folder with the name of the game.

| | |
|---|---|
| a picture | `share_picture` |
| any other file | `share_file` |
| a clip | `begin_clip` `share_clip` |
| how it went | `how_shared` `shared_place` |

## Watch out for

- Take the picture before the menus are drawn if they should not be in it.
- TikTok does not want marks and links of others in what is put there.
- Posting straight to TikTok needs an app that TikTok has looked through, and until then what it posts
  is seen by nobody else. That is why sharing goes by the phone.
