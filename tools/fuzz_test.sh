#!/usr/bin/env bash
# The compiler answers damaged programs with an error that says where, and what it does take is code that clang takes too:
# a few hundred of them, always the same. tools/fuzz.sh says how, and hunt.yml looks each night among new ones.
exec env ITERS="${ITERS:-400}" SEED="${SEED:-1}" bash "$(dirname "$0")/fuzz.sh"
