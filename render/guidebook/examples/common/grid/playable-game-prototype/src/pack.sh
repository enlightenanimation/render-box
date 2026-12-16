#!/bin/sh
# sandbox.run (runtime bash, entry src/pack.sh): zips the page into the web build interactive.play takes.
set -eu
mkdir -p out
zip -q -j out/build.zip index.html
