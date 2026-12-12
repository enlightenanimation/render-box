# sandbox.run

Render Box operation · `op:sandbox.run`

Runs your own script over the call's inputs: runtime python (numpy, Pillow, matplotlib on Agg), node (Node 22) or bash (on PATH: ffmpeg, ffprobe, tesseract, typst, whisper-cli, dot, vips, resvg, pdflatex, jq; Blender is...

- Source: ops.py (OPS['sandbox.run'])
- Status: offered
- State: world_source
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: custom code, run a script, sandbox.run, 沙箱脚本

## Guidance

Runs your own script over the call's inputs: runtime python (numpy, Pillow, matplotlib on Agg), node (Node 22) or bash (on PATH: ffmpeg, ffprobe, tesseract, typst, whisper-cli, dot, vips, resvg, pdflatex, jq; Blender is /opt/render/blender/blender), entry one of the inputs, argv its arguments. A bash entry also reaches /opt/tools/venv/bin/python (numpy, Pillow, OpenCV, MediaPipe) and /opt/tools/ml/bin/python (torch on CPU, transformers, rembg, onnxruntime). The light set adds, by venv: PySceneDetect, mido, pysubs2, OpenTimelineIO, trackers and scipy in /opt/tools/venv, whose MediaPipe reads the face, pose and hand bundles in /opt/tools/models; librosa, soundfile, torchaudio and beat_this (run it with dbn=False) in /opt/tools/ml, with Depth Anything V2 Small at /opt/tools/models/depth-anything-v2-small for its transformers; and on PATH rhubarb (amd64 only), fluidsynth (the program, no Python binding) and vmaf. The hosted and the open image both carry it. The studio kit (docs/agents.md: audio sheets, the mix gate, the not-slide check) runs here as inputs. No internet; it runs as an unprivileged user in its own process namespace, and everything it started dies at the wall. Outputs: tree (default) returns every file under out/ (at most 64); declared returns the paths you list. You pay for the seconds your script runs, including a run that fails or exhausts the machine's memory (64 GiB on the hosted CPU machine) or its disk. For many independent runs (seeds, settings, inputs), send one call with items, one argv each, or separate calls started together: each runs on its own 16 vCPU machine at once, not one after another. State: world source. Kept in a world, its outputs are source that people and agents go on editing; a merge merges them by unit or by line.

## Links

- uses [beat-this](../tool/beat-this.md) (`tool:beat-this`): ops.py row sandbox.run: its guidance names beat_this
- uses [beat_this-final0](../tool/beat-this-final0.md) (`tool:beat-this-final0`): ops.py row sandbox.run: its guidance names beat_this
- uses [beat_this-small0](../tool/beat-this-small0.md) (`tool:beat-this-small0`): ops.py row sandbox.run: its guidance names beat_this
- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row sandbox.run: its guidance names Blender
- uses [depth-anything-v2-small](../tool/depth-anything-v2-small.md) (`tool:depth-anything-v2-small`): ops.py row sandbox.run: its guidance names Depth Anything V2 Small
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): ops.py row sandbox.run: its guidance names ffmpeg
- uses [fluidsynth](../tool/fluidsynth.md) (`tool:fluidsynth`): ops.py row sandbox.run: its guidance runs fluidsynth: "…depth-anything-v2-small for its transformers; and on PATH rhubarb (amd64 only), fluidsynth (the program, no Python binding) and vmaf. The hosted and the open image both c…"
- uses [librosa](../tool/librosa.md) (`tool:librosa`): ops.py row sandbox.run: its guidance names librosa
- uses [matplotlib](../tool/matplotlib.md) (`tool:matplotlib`): ops.py row sandbox.run: its guidance names matplotlib
- uses [mediapipe](../tool/mediapipe.md) (`tool:mediapipe`): ops.py row sandbox.run: its guidance names MediaPipe
- uses [mido](../tool/mido.md) (`tool:mido`): ops.py row sandbox.run: its guidance names mido
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row sandbox.run: its guidance names numpy
- uses [onnxruntime](../tool/onnxruntime.md) (`tool:onnxruntime`): ops.py row sandbox.run: its guidance names onnxruntime
- uses [opencv-contrib-python](../tool/opencv-contrib-python.md) (`tool:opencv-contrib-python`): ops.py row sandbox.run: its guidance names OpenCV
- uses [opentimelineio](../tool/opentimelineio.md) (`tool:opentimelineio`): ops.py row sandbox.run: its guidance names OpenTimelineIO
- uses [pillow](../tool/pillow.md) (`tool:pillow`): ops.py row sandbox.run: its guidance names Pillow
- uses [pysubs2](../tool/pysubs2.md) (`tool:pysubs2`): ops.py row sandbox.run: its guidance names pysubs2
- uses [rembg](../tool/rembg.md) (`tool:rembg`): ops.py row sandbox.run: its guidance names rembg
- uses [resvg](../tool/resvg.md) (`tool:resvg`): ops.py row sandbox.run: its guidance names resvg
- uses [rhubarb](../tool/rhubarb.md) (`tool:rhubarb`): ops.py row sandbox.run: its guidance runs rhubarb: "…at /opt/tools/models/depth-anything-v2-small for its transformers; and on PATH rhubarb (amd64 only), fluidsynth (the program, no Python binding) and vmaf. The hosted…"
- uses [scenedetect](../tool/scenedetect.md) (`tool:scenedetect`): ops.py row sandbox.run: its guidance names PySceneDetect
- uses [scipy](../tool/scipy.md) (`tool:scipy`): ops.py row sandbox.run: its guidance names scipy
- uses [soundfile](../tool/soundfile.md) (`tool:soundfile`): ops.py row sandbox.run: its guidance names soundfile
- uses [torchaudio](../tool/torchaudio.md) (`tool:torchaudio`): ops.py row sandbox.run: its guidance names torchaudio
- uses [trackers](../tool/trackers.md) (`tool:trackers`): ops.py row sandbox.run: its guidance runs trackers: "…The light set adds, by venv: PySceneDetect, mido, pysubs2, OpenTimelineIO, trackers and scipy in /opt/tools/venv, whose MediaPipe reads the face, pose and hand bun…"
- uses [transformers](../tool/transformers.md) (`tool:transformers`): ops.py row sandbox.run: its guidance names transformers
- uses [typst](../tool/typst.md) (`tool:typst`): ops.py row sandbox.run: its guidance runs typst: "…atplotlib on Agg), node (Node 22) or bash (on PATH: ffmpeg, ffprobe, tesseract, typst, whisper-cli, dot, vips, resvg, pdflatex, jq; Blender is /opt/render/blender/bl…"
- uses [vmaf](../tool/vmaf.md) (`tool:vmaf`): ops.py row sandbox.run: its guidance names vmaf

## Linked from

- [render-box-3d-assets](../skill/render-box-3d-assets.md) (`skill:render-box-3d-assets`) uses this
- [render-box-3d-code-eval](../skill/render-box-3d-code-eval.md) (`skill:render-box-3d-code-eval`) uses this
- [render-box-audio](../skill/render-box-audio.md) (`skill:render-box-audio`) uses this
- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-detect-track-depth](../skill/render-box-detect-track-depth.md) (`skill:render-box-detect-track-depth`) uses this
- [render-box-documents-diagrams](../skill/render-box-documents-diagrams.md) (`skill:render-box-documents-diagrams`) uses this
- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this
- [render-box-glsl](../skill/render-box-glsl.md) (`skill:render-box-glsl`) uses this
- [render-box-image-convert-vector](../skill/render-box-image-convert-vector.md) (`skill:render-box-image-convert-vector`) uses this
- [render-box-join-subtitles-package](../skill/render-box-join-subtitles-package.md) (`skill:render-box-join-subtitles-package`) uses this
- [render-box-lottie-thorvg](../skill/render-box-lottie-thorvg.md) (`skill:render-box-lottie-thorvg`) uses this
- [render-box-manim](../skill/render-box-manim.md) (`skill:render-box-manim`) uses this
- [render-box-procedural](../skill/render-box-procedural.md) (`skill:render-box-procedural`) uses this
- [render-box-read-text](../skill/render-box-read-text.md) (`skill:render-box-read-text`) uses this
- [render-box-robotics-export](../skill/render-box-robotics-export.md) (`skill:render-box-robotics-export`) uses this
- [render-box-sound-synthesis](../skill/render-box-sound-synthesis.md) (`skill:render-box-sound-synthesis`) uses this
- [render-box-speech](../skill/render-box-speech.md) (`skill:render-box-speech`) uses this
- [render-box-speech-recognition-detail](../skill/render-box-speech-recognition-detail.md) (`skill:render-box-speech-recognition-detail`) uses this
- [render-box-studio](../skill/render-box-studio.md) (`skill:render-box-studio`) uses this
- [render-box-threejs](../skill/render-box-threejs.md) (`skill:render-box-threejs`) uses this
- [render-box-timefunc](../skill/render-box-timefunc.md) (`skill:render-box-timefunc`) uses this
- [render-box-vision-measure](../skill/render-box-vision-measure.md) (`skill:render-box-vision-measure`) uses this
- [render-box-web-motion-libraries](../skill/render-box-web-motion-libraries.md) (`skill:render-box-web-motion-libraries`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-anchors](../skill/render-studio-anchors.md) (`skill:render-studio-anchors`) uses this
- [render-studio-animatic](../skill/render-studio-animatic.md) (`skill:render-studio-animatic`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [render-studio-assets-matte](../skill/render-studio-assets-matte.md) (`skill:render-studio-assets-matte`) uses this
- [render-studio-brief](../skill/render-studio-brief.md) (`skill:render-studio-brief`) uses this
- [render-studio-edit](../skill/render-studio-edit.md) (`skill:render-studio-edit`) uses this
- [render-studio-frames-are-film](../skill/render-studio-frames-are-film.md) (`skill:render-studio-frames-are-film`) uses this
- [render-studio-gates](../skill/render-studio-gates.md) (`skill:render-studio-gates`) uses this
- [render-studio-grade-deliver](../skill/render-studio-grade-deliver.md) (`skill:render-studio-grade-deliver`) uses this
- [render-studio-lighting](../skill/render-studio-lighting.md) (`skill:render-studio-lighting`) uses this
- [render-studio-look-dev](../skill/render-studio-look-dev.md) (`skill:render-studio-look-dev`) uses this
- [render-studio-mix](../skill/render-studio-mix.md) (`skill:render-studio-mix`) uses this
- [render-studio-premise](../skill/render-studio-premise.md) (`skill:render-studio-premise`) uses this
- [render-studio-previs](../skill/render-studio-previs.md) (`skill:render-studio-previs`) uses this
- [render-studio-score-sound](../skill/render-studio-score-sound.md) (`skill:render-studio-score-sound`) uses this
- [render-studio-script](../skill/render-studio-script.md) (`skill:render-studio-script`) uses this
- [render-studio-shot-cards](../skill/render-studio-shot-cards.md) (`skill:render-studio-shot-cards`) uses this
- [render-studio-shots](../skill/render-studio-shots.md) (`skill:render-studio-shots`) uses this
- [render-studio-story-bible](../skill/render-studio-story-bible.md) (`skill:render-studio-story-bible`) uses this
- [render-studio-storyboard](../skill/render-studio-storyboard.md) (`skill:render-studio-storyboard`) uses this
- [render-studio-voice](../skill/render-studio-voice.md) (`skill:render-studio-voice`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Python interpreter script arguments](https://docs.python.org/3/library/sys.html#sys.argv) · Reviewed 2026-12-12 · sandbox.run with runtime python invokes the graphics interpreter on the supplied .py entry. The script receives argv strings after the script name, each limited by the wrapper to 4096 characters.
  **Limit** · Python argument semantics establish neither isolation nor installed packages. Node and Bash have separate entry rules, and local isolation depends on the engine.
