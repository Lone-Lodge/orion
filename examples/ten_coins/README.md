# Tio mynt

A small whole game in one file: take the ten coins before the 30 seconds are over. WASD or the
arrow keys walk, shift runs, R begins again. The coins lie where `ten_coins.scene` says; save it
while the game runs and they move.

```sh
cd examples/ten_coins
orbit run ten_coins.or
orbit run ten_coins.or -- test    # a round won and a round lost, without a window
```
