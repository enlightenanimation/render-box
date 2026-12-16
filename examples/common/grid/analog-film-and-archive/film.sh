#!/bin/bash
# Analog film and archive, first test: halation, vignette and grain on a test clip.
# Runs in sandbox.run (runtime bash; ffmpeg is on PATH). Written, not run.
# Under test: split, curves, gblur, colorchannelmixer, blend, vignette, noise.
# Order matters: halation, then vignette, then grain last at delivery size.
set -euo pipefail
mkdir -p out

W=512; H=288; FPS=24; SECONDS_LONG=2

# 1. the plain clip
ffmpeg -hide_banner -y -f lavfi -i "testsrc2=size=${W}x${H}:rate=${FPS}:duration=${SECONDS_LONG}" \
  -pix_fmt yuv420p -c:v libopenh264 out/plain.mp4      # unverified: encoder name inside the sandbox

# 2. the film finish, one filter graph
#
#  [base] ------------------------------------------.
#  [hi] highlights only -> blur -> tint red-orange -> screen over base at 0.25
#
#  curves : everything under 0.8 goes to black, so only highlights remain
#  gblur  : sigma 12 px at 512 wide (about 0.5 % of a 2K frame, scaled)   # unverified: sigma against real halation
#  colorchannelmixer : keep red, most of green gone, blue gone -> red-orange glow
#  blend  : screen mode adds the glow without clipping; all_opacity is the strength
#  vignette : darkens corners; angle PI/5 is mild
#  noise  : alls = strength 6, allf=t = changes every frame, all_seed fixes the pattern
GRAPH="
[0:v]format=gbrp,split=2[base][hi];
[hi]curves=all='0/0 0.8/0 1/1',gblur=sigma=12,
    colorchannelmixer=rr=1.0:gg=0.35:bb=0.10[glow];
[base][glow]blend=all_mode=screen:all_opacity=0.25,
    vignette=angle=PI/5,
    noise=alls=6:allf=t:all_seed=7,
    format=yuv420p[out]
"

ffmpeg -hide_banner -y -i out/plain.mp4 -filter_complex "${GRAPH}" -map "[out]" \
  -c:v libopenh264 -b:v 4M out/film.mp4                # grain needs bitrate: 4 Mbit/s at this size

# 3. not in this test, listed so the next one can add them one at a time:
#    - stock LUT: lut3d=file=stock.cube before the halation (no LUT is held today)
#    - gate weave: crop with a slowly varying offset, e.g.
#        crop=iw-4:ih-4:2+1.2*sin(2*PI*t*1.3):2+0.8*sin(2*PI*t*0.9),scale=${W}:${H}
#      # unverified: whether crop evaluates x and y per frame in this build
#    - flicker: exposure with a per-frame value sent by sendcmd (the eq filter needs a GPL build)

echo "wrote out/plain.mp4 out/film.mp4"
