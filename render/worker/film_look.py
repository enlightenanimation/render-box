"""``image.film_look``: film-stock looks computed by code. Each look is a short list of numbers (a tone curve, a
lifted black, saturation, a tint for shadows and one for highlights, or a black-and-white mix), written out as a
33-point .cube any editor reads and, for a picture, applied with halation (bright areas bleed a red-orange glow, as
light scattered in a film's base does) and grain (seeded, strongest in the mid-tones). The looks are our own curves
named for the kind of stock they resemble: none is measured from a maker's data. numpy and Pillow."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping

OUT = Path("out")
MAX_PIXELS = 8_300_000
CLIP_PIXELS = 1920 * 1080
CLIP_SECONDS = 120
#: Rec. 709 weights for red, green and blue.
LUMA = (0.2126, 0.7152, 0.0722)
#: The glow's colour: light that passes the red-sensitive layer last scatters back red-orange.
HALO = (1.0, 0.35, 0.15)
#: contrast (0 none, 1 a full S-curve), lift (the black level), ceiling (the white level), sat, shadow and highlight
#: tints (added red, green, blue), mono (the mix of red, green and blue a black-and-white stock sees, or none).
LOOKS: dict[str, dict[str, Any]] = {
    "warm_negative": {"contrast": 0.25, "lift": 0.03, "ceiling": 0.97, "sat": 0.92, "shadow": (-0.01, 0.01, 0.03), "high": (0.04, 0.02, -0.03)},
    "cool_negative": {"contrast": 0.3, "lift": 0.03, "ceiling": 0.97, "sat": 0.9, "shadow": (-0.02, 0.01, 0.04), "high": (-0.01, 0.01, 0.02)},
    "print_contrast": {"contrast": 0.6, "lift": 0.01, "ceiling": 0.98, "sat": 1.05, "shadow": (-0.02, 0.0, 0.03), "high": (0.03, 0.01, -0.02)},
    "slide_vivid": {"contrast": 0.7, "lift": 0.0, "ceiling": 1.0, "sat": 1.3, "shadow": (0.0, 0.0, 0.02), "high": (0.01, 0.0, -0.01)},
    "faded_archive": {"contrast": 0.1, "lift": 0.09, "ceiling": 0.9, "sat": 0.7, "shadow": (0.02, 0.0, -0.01), "high": (0.03, 0.02, -0.04)},
    "night_tungsten": {"contrast": 0.4, "lift": 0.02, "ceiling": 0.96, "sat": 0.95, "shadow": (-0.03, 0.0, 0.05), "high": (0.06, 0.02, -0.05)},
    "bw_soft": {"contrast": 0.2, "lift": 0.04, "ceiling": 0.96, "sat": 0.0, "shadow": (0.0, 0.0, 0.0), "high": (0.0, 0.0, 0.0), "mono": (0.3, 0.59, 0.11)},
    "bw_hard": {"contrast": 0.9, "lift": 0.0, "ceiling": 1.0, "sat": 0.0, "shadow": (0.0, 0.0, 0.0), "high": (0.0, 0.0, 0.0), "mono": (0.5, 0.4, 0.1)},
}
SIZES = (17, 33, 65)


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The picture gave no result worth using."""


def grade(rgb: Any, look: Mapping[str, Any], strength: float = 1.0) -> Any:
    """``rgb`` (floats 0 to 1, last axis red, green, blue) through a look; ``strength`` mixes it with the input."""
    import numpy as np
    x = np.clip(np.asarray(rgb, dtype=np.float64), 0.0, 1.0)
    if look.get("mono"):
        x = np.repeat((x @ np.array(look["mono"]))[..., None], 3, axis=-1)
    x = x + (x * x * (3 - 2 * x) - x) * look["contrast"]              # an S-curve mixed in by the look's contrast
    x = look["lift"] + x * (look["ceiling"] - look["lift"])
    light = (x @ np.array(LUMA))[..., None]
    x = light + (x - light) * look["sat"]
    x = x + np.array(look["shadow"]) * (1 - light) ** 2 + np.array(look["high"]) * light ** 2
    return np.clip(np.asarray(rgb) + (np.clip(x, 0.0, 1.0) - np.asarray(rgb)) * strength, 0.0, 1.0)


def cube(look: Mapping[str, Any], size: int, strength: float, title: str) -> str:
    """The look as .cube text: red changes fastest, as the format asks."""
    import numpy as np
    steps = np.linspace(0.0, 1.0, size)
    blue, green, red = np.meshgrid(steps, steps, steps, indexing="ij")
    table = grade(np.stack([red, green, blue], axis=-1).reshape(-1, 3), look, strength)
    lines = [f'TITLE "{title}"', f"LUT_3D_SIZE {size}", "DOMAIN_MIN 0.0 0.0 0.0", "DOMAIN_MAX 1.0 1.0 1.0"]
    return "\n".join(lines + [f"{r:.6f} {g:.6f} {b:.6f}" for r, g, b in table]) + "\n"


def film_look(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    try:
        import numpy as np
        from PIL import Image
    except ImportError:
        raise Absent("this image lacks numpy or Pillow") from None
    unknown = set(params) - {"look", "image", "video", "strength", "grain", "grain_size", "halation", "size", "seed"}
    if unknown:
        raise Refusal(f"params.{sorted(unknown)[0]} is not one of this op's")
    name = params.get("look")
    if name not in LOOKS:
        raise Refusal(f"params.look is one of {', '.join(LOOKS)}")
    look, strength, size = LOOKS[name], float(params.get("strength", 1.0)), int(params.get("size", 33))
    grain, halation = float(params.get("grain", 0.3)), float(params.get("halation", 0.3))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "look.cube").write_text(cube(look, size, strength, name))
    report = {"op": "image.film_look", "look": name, "numbers": {k: list(v) if isinstance(v, tuple) else v for k, v in look.items()},
              "strength": strength, "cube": {"file": "out/look.cube", "size": size, "holds": "the colour only: grain and "
                                             "halation depend on the picture and are not in a LUT"},
              "basis": "our own curves, named for the kind of stock they resemble; not measured from a maker's data"}
    if params.get("image") and params.get("video"):
        raise Refusal("params.image and params.video: name one")
    seed, cell = int(params.get("seed", 0)), max(1, int(params.get("grain_size", 1)))
    if params.get("image"):
        try:
            with Image.open(str(params["image"])) as opened:
                source = opened.convert("RGB")
        except (OSError, ValueError):
            raise Failure(f"{params['image']} is not a picture") from None
        width, height = source.size
        if width * height > MAX_PIXELS:
            raise Failure(f"the picture is {width}x{height}: this op takes up to {MAX_PIXELS} pixels (3840x2160)")
        x = finish(np.asarray(source, dtype=np.float64) / 255.0, look, strength, grain, halation, cell,
                   np.random.default_rng(seed))
        Image.fromarray(x).save(OUT / "look.png")
        report["picture"] = {"file": "out/look.png", "size": [width, height], "grain": grain, "halation": halation,
                             "seed": seed, "depth": "8 bits a channel"}
    if params.get("video"):
        report["clip"] = clip(str(params["video"]), look, strength, grain, halation, cell, seed, tools)
    (OUT / "look.json").write_text(json.dumps(report, indent=1) + "\n")
    return {"look": name, "picture": bool(params.get("image")), "clip": bool(params.get("video"))}


def finish(x: Any, look: Mapping[str, Any], strength: float, grain: float, halation: float, cell: int, dice: Any) -> Any:
    """One display-referred frame (floats 0 to 1, height by width by 3) through halation, the look and grain, as 8-bit
    RGB. ``dice`` draws the grain, so a clip that gives each frame its own draw has grain that moves like film's."""
    import numpy as np
    from PIL import Image, ImageFilter
    height, width = x.shape[:2]
    if halation > 0:
        bright = np.clip(((x @ np.array(LUMA)) - 0.75) / 0.25, 0.0, 1.0) ** 2
        spread = Image.fromarray((bright * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(max(2.0, 0.012 * width)))
        glow = (np.asarray(spread, dtype=np.float64) / 255.0)[..., None] * np.array(HALO) * 0.6 * halation
        x = 1 - (1 - x) * (1 - np.clip(glow, 0.0, 1.0))
    x = grade(x, look, strength)
    if grain > 0:
        small = dice.normal(0.0, 1.0, (-(-height // cell), -(-width // cell))).astype(np.float32)
        noise = np.asarray(Image.fromarray(small).resize((width, height), Image.BILINEAR), dtype=np.float64)
        light = x @ np.array(LUMA)
        x = x + (noise * 0.08 * grain * np.sqrt(np.clip(4 * light * (1 - light), 0.0, 1.0) + 0.05))[..., None]
    return (np.clip(x, 0.0, 1.0) * 255 + 0.5).astype(np.uint8)


def clip(path: str, look: Mapping[str, Any], strength: float, grain: float, halation: float, cell: int, seed: int,
         tools: Mapping[str, str]) -> dict[str, Any]:
    """The whole look on a clip in one call: every frame read through FFmpeg, finished like a picture with its own grain
    draw (seed plus the frame's number), and written as out/look.mp4 (H.264, CRF 16) with the clip's sound copied."""
    import subprocess
    import numpy as np
    ffmpeg, ffprobe = tools.get("ffmpeg"), tools.get("ffprobe")
    if not ffmpeg or not ffprobe or not Path(ffmpeg).exists() or not Path(ffprobe).exists():
        raise Absent("this image lacks FFmpeg")
    probe = subprocess.run([ffprobe, "-v", "error", "-select_streams", "v:0", "-show_entries",
                            "stream=width,height,r_frame_rate:format=duration", "-of", "json", path],
                           capture_output=True, text=True, check=False)
    try:
        facts = json.loads(probe.stdout)
        stream = facts["streams"][0]
        width, height, rate = int(stream["width"]), int(stream["height"]), str(stream["r_frame_rate"])
        num, _, den = rate.partition("/")
        fps = float(num) / float(den or 1)
        seconds = float(facts.get("format", {}).get("duration") or 0)
    except (ValueError, KeyError, IndexError, ZeroDivisionError):
        raise Failure(f"{path} is not a clip FFmpeg can read") from None
    if width * height > CLIP_PIXELS:
        raise Failure(f"the clip is {width}x{height}: a clip takes up to {CLIP_PIXELS} pixels (1920x1080)")
    if seconds > CLIP_SECONDS:
        raise Failure(f"the clip lasts {seconds:.1f} s: a clip takes up to {CLIP_SECONDS} s")
    quiet = ["-nostdin", "-hide_banner", "-loglevel", "error"]
    reader = subprocess.Popen([ffmpeg, *quiet, "-i", path, "-map", "0:v:0", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                              stdout=subprocess.PIPE)
    writer = subprocess.Popen([ffmpeg, *quiet, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}",
                               "-framerate", rate, "-i", "pipe:0", "-i", path, "-map", "0:v", "-map", "1:a?",
                               "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-c:a", "copy", "-shortest",
                               "-movflags", "+faststart", str(OUT / "look.mp4")], stdin=subprocess.PIPE)
    size, frames = width * height * 3, 0
    try:
        while True:
            raw = reader.stdout.read(size)
            if len(raw) < size:
                break
            frame = np.frombuffer(raw, dtype=np.uint8).reshape(height, width, 3) / 255.0
            writer.stdin.write(finish(frame, look, strength, grain, halation, cell,
                                      np.random.default_rng([seed, frames])).tobytes())
            frames += 1
    except (BrokenPipeError, OSError):
        pass
    finally:
        reader.stdout.close()
        writer.stdin.close()
    if reader.wait() or writer.wait() or not frames:
        raise Failure(f"{path} gave no frames FFmpeg could finish ({frames} read)")
    return {"file": "out/look.mp4", "size": [width, height], "fps": round(fps, 3), "frames": frames, "grain": grain,
            "halation": halation, "seed": seed, "grain_moves": "each frame draws its own grain from (seed, frame)",
            "codec": "H.264 yuv420p CRF 16, sound copied"}
