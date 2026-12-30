# The same work in Orion, Flecs, EnTT and Bevy

100,000 things with nine components, and the same systems over them. Every line is a name and milliseconds.

```sh
dist/orbit.exe run tests/bench/ecs/things.or
# flecs.h and flecs.c from https://github.com/SanderMertens/flecs (distr/), entt.hpp from https://github.com/skypjack/entt (single_include/), laid here
gcc -O3 -march=x86-64-v3 -std=gnu11 flecs.c flecs_whole.c -o flecs -lm -lpthread && ./flecs && ./flecs 4
g++ -O3 -march=x86-64-v3 -std=c++20 entt.cpp -o entt && ./entt
(cd bevy && RUSTFLAGS="-C target-cpu=x86-64-v3" cargo run --release)
```

The library's own `flecs.c` is called `flecs_whole.c` here. Orion is built as a game is: for any x86-64, without AVX.
