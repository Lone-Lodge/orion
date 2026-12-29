# Tio mynt

A small whole game: take the ten coins before the 30 seconds are over. WASD or the
arrow keys walk, shift runs, R begins again. The coins lie where `scenes/start.scene` says; save it
while the game runs and they move. What is on the screen is in `ui/round.ui`.

```sh
cd examples/ten_coins
orbit run
orbit test    # a round won and begun again, and a round lost, without a window
```
