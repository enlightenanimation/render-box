"""video.character_reference on python.vision. All sources are staged, consented files.

The preparation report pins the real key frame to a recording or verified account binding. A later check never
substitutes a generated still for that frame. Numeric gates reject a take but cannot approve
one on the person's behalf. The contact sheet is evidence for the remaining visual checks.
"""
from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
import tempfile
import unicodedata
from fractions import Fraction
from pathlib import Path
from statistics import median
from typing import NamedTuple

import numpy as np

SCHEMA = "render.character_reference.v1"
OUT = Path("out")
LOCAL = ("-protocol_whitelist", "file,pipe")
ANGLES = (0, 30, -30, 55, -55)
SHARPNESS_FLOOR = 30.0  # variance on a normalized 160 x 160 face
RATIOS = ("jaw", "nose", "height")
PHOTO_MATCH = .363  # SFace's threshold for comparing two different real photographs


class Absent(Exception):
    """A model needed to perform the check is not installed."""


class Failure(Exception):
    """A worker failure that cannot be fixed by reshooting."""


def consent_line(language: str, speaking: bool) -> str:
    if language == "zh":
        return "我是这段视频里的人。我同意在 Superdirector 上使用我的面容" + ("和声音" if speaking else "") + "制作 AI 视频。"
    return ("I am the person in this recording. I agree to use my face" + (" and voice" if speaking else "")
            + " for AI videos on Superdirector.")


def grant(p, consent):
    files = {k: Path(p[k]) for k in ("recording", "video", "voice", "reference") if k in p}
    files.update({f"photo{i}": Path(name) for i, name in enumerate(p.get("photos", []), 1)})
    if "recording" in files:
        roles = consent.PERFORMANCE + (("voice_owner",) if "voice" in files else ())
        try:
            record = consent.check(p["consent"], files, roles)
        except OSError:
            raise consent.ConsentRefusal("CONSENT_MISMATCH", "A consented input file is unavailable.") from None
    else:
        files.update({k: Path(p[k]) for k in ("head", "disclosure_name") if k in p})
        speaks = "voice" in files if p["mode"] == "prepare" else p.get("speaking")
        record = consent.tracked(p, files, op="video.character_reference", mode=p["mode"], speaking=speaks)
        if not record:
            raise consent.ConsentRefusal("CONSENT_REQUIRED", "Supply the spoken line or use your verified self account.")
    if p["mode"] == "prepare":
        return record, None
    try:
        if Path(p["head"]).stat().st_size > 256 * 1024:
            raise ValueError
        head = json.loads(Path(p["head"]).read_text())
        if (head["schema"] != SCHEMA or head["mode"] != "prepare" or head["passed"] is not True
                or head["keySha256"] != record["inputs"]["reference"]
                or head.get("recordingSha256") != record["inputs"].get("recording")
                or head.get("bindingSha256") != record.get("bindingSha256")
                or head["project"] != record["project"]
                or any(not math.isfinite(head["shape"][k]) or head["shape"][k] <= 0 for k in RATIOS)):
            raise ValueError
        if type(head["speaking"]) is not bool or p.get("speaking", False) and not head["speaking"]:
            raise ValueError
    except (OSError, KeyError, ValueError, TypeError):
        raise consent.ConsentRefusal("CONSENT_MISMATCH", "Use the original account or recording, preparation report and key frame.") from None
    return record, head


def _media(cmd, reason):
    done = subprocess.run([str(c) for c in cmd], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    if done.returncode or not done.stdout:
        raise ValueError(reason)
    return done.stdout


def _probe(tools, path, *, still=False):
    info = json.loads(_media([tools["ffprobe"], "-v", "error", *LOCAL, "-select_streams", "v:0", "-show_entries",
                              "stream=width,height,duration,avg_frame_rate:stream_side_data=rotation:format=duration",
                              "-of", "json", "-i", path], "unreadable_video"))
    try:
        stream = info["streams"][0]
        width, height = int(stream["width"]), int(stream["height"])
        if any(int(side.get("rotation", 0)) % 180 for side in stream.get("side_data_list", ())):
            width, height = height, width
        seconds = 0 if still else float(stream.get("duration") or info["format"]["duration"])
        fps = 1 if still else float(Fraction(stream["avg_frame_rate"]))
        if not (0 < width <= 8192 and 0 < height <= 8192 and width * height <= 36_000_000
                and math.isfinite(seconds) and 0 < fps <= 240):
            raise ValueError
        return width, height, seconds, fps
    except (KeyError, IndexError, TypeError, ValueError, ZeroDivisionError):
        raise ValueError("unreadable_video") from None


def _read(tools, path, size, fps, count, *, select=None):
    """Stream downscaled frames, retaining only selected full-resolution pictures on the second pass."""
    w, h = size
    filters = [f"fps={fps}:round=near:start_time=0"]
    if select is not None:
        filters.append("select=" + "+".join(f"eq(n\\,{i})" for i in sorted(select)))
    filters.append(f"scale={w}:{h}")
    cmd = [tools["ffmpeg"], "-nostdin", "-v", "error", *LOCAL, "-i", path, "-map", "0:v:0",
           "-vf", ",".join(filters), "-fps_mode", "passthrough", "-frames:v", str(count),
           "-f", "rawvideo", "-pix_fmt", "bgr24", "pipe:1"]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as proc:
        try:
            while True:
                data = proc.stdout.read(w * h * 3)
                if not data:
                    break
                if len(data) != w * h * 3:
                    raise ValueError("incomplete_frame")
                yield np.frombuffer(data, dtype=np.uint8).reshape(h, w, 3)
        finally:
            proc.stdout.close()
        if proc.wait():
            raise ValueError("unreadable_video")


def _size(width, height, side):
    ratio = min(1, side / max(width, height))
    return max(1, round(width * ratio)), max(1, round(height * ratio))


def _jpeg(frame):
    import cv2
    ok, data = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 96])
    if not ok:
        raise Failure("The worker could not encode a reference image.")
    return data.tobytes()


def _tile(target, frame):
    import cv2
    h, w = target.shape[:2]
    a, b = frame.shape[:2]
    scale = min(w / b, h / a)
    x, y = min(w, max(1, round(b * scale))), min(h, max(1, round(a * scale)))
    top, left = (h - y) // 2, (w - x) // 2
    target[top:top + y, left:left + x] = cv2.resize(frame, (x, y), interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR)


def grid(frames):
    """Four cells with an eight pixel gutter. Extra supplied photos share cells in pairs."""
    if not 4 <= len(frames) <= 8:
        raise ValueError("insufficient_frames")
    cols = 2 if len(frames) > 4 else 1
    cell = min(1500, max(360, round(median(f.shape[1] / f.shape[0] for f in frames) * 764 * cols)))
    target = np.full((1536, cell * 2 + 8, 3), 255, np.uint8)
    for i, frame in enumerate(frames):
        left, top = (i % 2) * (cell + 8), (i % 4 // 2) * 772
        paired = i % 4 < len(frames) - 4
        width = (cell - 8) // 2 if paired else cell
        if i >= 4:
            left += width + 8
        _tile(target[top:top + 764, left:left + width], frame)
    return target


class Face(NamedTuple):
    index: int
    yaw: float
    pitch: float
    rect: tuple[float, float, float, float]
    sharpness: float
    shape: dict[str, float]
    mouth: float

    @property
    def height(self):
        return self.rect[3] - self.rect[1]


def crop(frame, rect, padding=0):
    h, w = frame.shape[:2]
    x1, y1, x2, y2 = rect
    return frame[max(0, int((y1 - padding) * h)):min(h, math.ceil((y2 + padding) * h)),
                 max(0, int((x1 - padding) * w)):min(w, math.ceil((x2 + padding) * w))]


class Vision:
    """MediaPipe measures geometry. SFace compares the same real frame to each eligible sample."""
    def __init__(self, tools, defer_matching=False):
        import mediapipe as mp
        self.mp = mp
        models = Path(tools["models"])
        task = models / "face_landmarker.task"
        zoo = models / "opencv-zoo"
        yunet = zoo / "face_detection_yunet/face_detection_yunet_2023mar.onnx"
        sface = zoo / "face_recognition_sface/face_recognition_sface_2021dec.onnx"
        pose = models / "pose_landmarker_lite.task"
        for model in (task, pose, yunet, sface):
            if not model.is_file():
                raise Absent(f"Missing character reference model {model.name}.")
        self._matching_paths = str(yunet), str(sface)
        self.matcher = None
        if not defer_matching:
            self._load_matching()
        vision = mp.tasks.vision
        self.mesh = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(model_asset_path=str(task)), num_faces=2,
            running_mode=vision.RunningMode.IMAGE, output_facial_transformation_matrixes=True))

        self.bodies = vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(model_asset_path=str(pose)), num_poses=2,
            running_mode=vision.RunningMode.IMAGE))

    def face(self, image, index, *, check_people=False):
        import cv2
        picture = self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
        if check_people and len(self.bodies.detect(picture).pose_landmarks) > 1:
            raise ValueError("multiple_faces")
        result = self.mesh.detect(picture)
        if not result.face_landmarks or not result.facial_transformation_matrixes:
            return None
        if len(result.face_landmarks) > 1:
            raise ValueError("multiple_faces")
        points = np.array([(p.x, p.y) for p in result.face_landmarks[0]]) * [image.shape[1], image.shape[0]]
        box = np.array([points.min(axis=0), points.max(axis=0)]) / [image.shape[1], image.shape[0]]
        rect = tuple(box.reshape(-1).tolist())
        patch = crop(image, rect)
        if min(patch.shape[:2]) < 16:
            return None
        gray = cv2.resize(cv2.cvtColor(patch, cv2.COLOR_BGR2GRAY), (160, 160))
        sharpness = float(cv2.Laplacian(gray, cv2.CV_64F).var())
        rot = np.asarray(result.facial_transformation_matrixes[0])
        yaw = math.degrees(math.atan2(rot[0, 2], rot[2, 2]))
        pitch = math.degrees(math.atan2(-rot[1, 2], math.hypot(rot[0, 2], rot[2, 2])))

        def distance(a, b):
            return float(np.linalg.norm(points[a] - points[b]))

        width = max(distance(234, 454), 1)
        shape = {k: distance(a, b) / width for k, (a, b) in zip(RATIOS, [(172, 397), (98, 327), (10, 152)])}
        return Face(index, yaw, pitch, rect, sharpness, shape, distance(13, 14) / max(1, distance(10, 152)))

    def _load_matching(self):
        import cv2
        yunet, sface = self._matching_paths
        self.detector = cv2.FaceDetectorYN.create(yunet, "", (320, 320), .6, .3, 5000)
        self.matcher = cv2.FaceRecognizerSF.create(sface, "")

    def feature(self, image):
        import cv2
        if self.matcher is None:
            self._load_matching()
        h, w = image.shape[:2]
        reduced = cv2.resize(image, _size(w, h, 960), interpolation=cv2.INTER_AREA)
        self.detector.setInputSize(reduced.shape[1::-1])
        _, faces = self.detector.detect(reduced)
        if faces is None:
            return None
        if len(faces) > 1:
            raise ValueError("multiple_faces")
        return self.matcher.feature(self.matcher.alignCrop(reduced, faces[0])).copy()

    def score(self, key, image):
        import cv2
        found = self.feature(image)
        return None if found is None else float(self.matcher.match(key, found, cv2.FaceRecognizerSF_FR_COSINE))



def eligible(face):
    return (face is not None and abs(face.pitch) <= 15 and face.height >= .20
            and min(face.rect) > 0 and max(face.rect) < 1 and face.sharpness >= SHARPNESS_FLOOR)


def picks(faces):
    """Pick distinct sharp frames in non-overlapping angular bins and name every missing view."""
    found, issues = {}, []
    for target in ANGLES:
        near = [face for face in faces if face is not None and abs(face.yaw - target) <= (10 if target == 0 else 12)]
        ok = [face for face in near if eligible(face)]
        if ok:
            found[target] = max(ok, key=lambda row: row.sharpness)
        else:
            reason = ("missing" if not near else "pitch" if all(abs(face.pitch) > 15 for face in near)
                      else "size" if all(face.height < .20 for face in near) else "blurry_or_cropped")
            issues.append(f"{reason}_angle_{target:+d}")
    return found, issues


def _shape(faces):
    return {key: median(f.shape[key] for f in faces) for key in RATIOS}


def _codec(carries):
    supported = carries.get("encoders", ())
    if "libx264" in supported:
        codec = ["-c:v", "libx264", "-crf", "16", "-preset", "veryfast"]
    elif carries.get("openh264"):
        codec = ["-c:v", "libopenh264", "-b:v", "8M"]
    elif "libsvtav1" in supported:
        codec = ["-c:v", "libsvtav1", "-preset", "10", "-crf", "22"]
    else:
        raise Absent("A reference clip needs H.264 or AV1 encoding.")
    return codec


def _clip(tools, video, start, dest, carries):
    codec = _codec(carries)
    cmd = [tools["ffmpeg"], "-nostdin", "-v", "error", "-y", *LOCAL, "-ss", str(start), "-i", video,
           "-map", "0:v:0", "-an", "-t", "3", "-vf",
           "scale=1920:1920:force_original_aspect_ratio=decrease:force_divisible_by=2,setsar=1",
           *codec, "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(dest)]
    if subprocess.run(cmd, stderr=subprocess.DEVNULL).returncode:
        raise Failure("The worker could not encode all three clips.")
    if abs(_probe(tools, dest)[2] - 3) > .15:
        raise ValueError("incomplete_clip")


LABEL_FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"


def _label(path, speaking):
    try:
        with Path(path).open("rb") as name_file:
            name = unicodedata.normalize("NFC", name_file.read(1025).decode("utf-8"))
    except (OSError, UnicodeError):
        raise ValueError("disclosure_name") from None
    if not 1 <= len(name) <= 100 or not name.isprintable() or not name.strip():
        raise ValueError("disclosure_name")
    return ("AI video and voice of " if speaking else "AI video of ") + name.strip()


def _wrap(text, font, width):
    rows, line = [], ""
    for char in text:
        if line and font.getlength(line + char) > width:
            prefix, _, tail = line.rpartition(" ")
            rows.append(prefix or line)
            line = tail if prefix else ""
        line += char
    return "\n".join([*rows, line])


def _disclose(p, tools, source, carries, label):
    from PIL import ImageFont
    w, h, seconds, fps = source
    size = max(12, round(min(w, h) / 32))
    try:
        font = ImageFont.truetype(LABEL_FONT, size)
    except OSError:
        raise Absent("The worker needs Noto Sans CJK for the disclosure label.") from None
    wrapped = _wrap(label, font, w * .86)
    if (wrapped.count("\n") + 1) * size * 1.6 > h * .35:
        raise ValueError("disclosure_name")
    dest = OUT / "disclosed.mp4"
    with tempfile.TemporaryDirectory(dir=OUT) as folder:
        # Keep even the file name in the filter worker-controlled. No expansion of percent escapes.
        local = OUT / Path(folder).name / "label.txt"
        local.write_text(wrapped, encoding="utf-8")
        overlay = (f"drawtext=fontfile={LABEL_FONT}:textfile={local}:expansion=none:fontsize={size}:"
                   f"fontcolor=white:box=1:boxcolor=black@0.72:boxborderw={size // 3}:x=w/20:y=h/20")
        cmd = [tools["ffmpeg"], "-nostdin", "-v", "error", "-y", *LOCAL, "-i", p["video"],
               "-map", "0:v:0", "-map", "0:a?", "-map_metadata", "-1", "-vf", overlay, *_codec(carries),
               "-c:a", "copy", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(dest)]
        if subprocess.run(cmd, stderr=subprocess.DEVNULL).returncode:
            raise Failure("The worker could not apply the disclosure label.")
    width, height, duration, _ = _probe(tools, dest)
    if (w, h) != (width, height) or abs(seconds - duration) > 1 / fps:
        raise Failure("The labeled video does not match the checked take.")


def _prepare(p, tools, carries, doc, vision, source):
    import cv2
    w, h, seconds, _ = source
    faces = [vision.face(frame, i, check_people=i % 4 == 0) for i, frame in enumerate(
        _read(tools, p["video"], _size(w, h, 960), 8, math.ceil(seconds * 8)))]
    angles, missing = picks(faces)
    doc["checks"].update(decoded=len(faces), faceFrames=sum(f is not None for f in faces),
                         angles=[{"time": f.index / 8, "target": a, "yaw": round(f.yaw, 1),
                                  "pitch": round(f.pitch, 1), "sharpness": round(f.sharpness, 2)}
                                 for a, f in angles.items()])
    if missing:
        doc["issueCodes"].extend(missing)
        return
    front = angles[0]
    candidates = [f for f in faces if eligible(f) and f not in angles.values()]
    photos = p.get("photos", [])
    extra = 8 + max(0, 4 - len(photos))
    if len(candidates) < extra:
        raise ValueError("insufficient_frames")
    selected = [candidates[int(i)] for i in np.linspace(0, len(candidates) - 1, extra)]
    ids = sorted(f.index for f in [*angles.values(), *selected])
    full = dict(zip(ids, _read(tools, p["video"], _size(w, h, 2560), 8, len(ids), select=ids)))
    if len(full) != len(ids):
        raise ValueError("incomplete_frame")
    first = _jpeg(full[front.index])
    key = vision.feature(cv2.imdecode(np.frombuffer(first, np.uint8), cv2.IMREAD_COLOR))
    if key is None:
        raise ValueError("unreadable_front")
    photo_images = []
    for i, path in enumerate(photos, 1):
        try:
            if not str(path).lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                raise ValueError
            _probe(tools, path, still=True)
            img = cv2.imread(str(path), cv2.IMREAD_COLOR)
            if img is None:
                raise ValueError
            # OpenCV applies the still's orientation on decode.
            img = cv2.resize(img, _size(img.shape[1], img.shape[0], 1536), interpolation=cv2.INTER_AREA)
            face = vision.face(img, -i, check_people=True)
            if not face or face.sharpness < SHARPNESS_FLOOR or (vision.score(key, img) or 0) < PHOTO_MATCH:
                raise ValueError
            photo_images.append(img)
        except ValueError:
            doc["issueCodes"].append(f"check_photo_{i}")
    if doc["issueCodes"]:
        return
    # Catch subject changes even when there is only ever one face on screen at a time.
    for face in selected:
        if abs(face.yaw) <= 18 and (vision.score(key, full[face.index]) or 0) < PHOTO_MATCH:
            raise ValueError("check_same_person")
    neutral = [f for f in faces if eligible(f) and abs(f.yaw) <= 10 and f.mouth < .04]
    if not neutral:
        raise ValueError("neutral_front")
    doc["shape"] = _shape(neutral)
    tiles = [full[f.index] for f in selected]
    images = [grid([full[angles[a].index] for a in ANGLES[1:]]),
              grid(photo_images + tiles[8:]),
              grid([crop(full[f.index], f.rect, .035) for f in (angles[a] for a in ANGLES[:4])]),
              grid(tiles[:4]), grid(tiles[4:8])]
    # grid copies its tiles. Release the selected full-resolution frames before
    # the encoder starts, keeping only the finished sheets and the front JPEG.
    del full, tiles, photo_images
    starts = [min(seconds - 3, max(0., angles[a].index / 8 - 1.5)) for a in (-55, 0, 55)]
    for i, start in enumerate(starts, 1):
        _clip(tools, p["video"], start, OUT / f"clip{i}.mp4", carries)
    (OUT / "img1.jpg").write_bytes(first)
    for i, image in enumerate(images, 2):
        (OUT / f"img{i}.jpg").write_bytes(_jpeg(image))
    doc["checks"]["clipStarts"] = starts
    doc["checks"]["photoCount"] = len(photos)


def face_gate(mode, scores):
    threshold = .70 if mode == "neutral" else .66
    observed = [float(score) for score in scores if score is not None and math.isfinite(score)]
    center, lowest = (median(observed), min(observed)) if observed else (None, None)
    return {"threshold": threshold, "median": center, "minimum": lowest, "counted": len(observed),
            "passed": bool(observed and len(observed) == len(scores) and center >= threshold and lowest >= .60)}


def turn_gate(track, deadline):
    """A real turn passes two opposite profiles separated by a rear interval, in that order.

    Do not interpolate a face through the back of the head. The reviewer checks the actual
    rear view in the sheet. A return via frontal poses or a profile reversal fails.
    """
    rows = [(t, yaw) for t, yaw in track if t <= deadline and yaw is not None]
    if not rows or abs(rows[0][1]) > 22 or rows[0][0] > .6:
        return {"passed": False, "reason": "start_front"}
    first = next(((i, yaw) for i, (_, yaw) in enumerate(rows) if abs(yaw) >= 43), None)
    if not first:
        return {"passed": False, "reason": "missing_profile"}
    i, angle = first
    sign = 1 if angle > 0 else -1
    j = next((n for n in range(i + 1, len(rows)) if sign * rows[n][1] <= -43), None)
    if j is None:
        return {"passed": False, "reason": "missing_opposite_profile"}
    rear = [(left, right) for left, right in zip(rows[i:j], rows[i + 1:j + 1])
            if sign * left[1] >= 35 and sign * right[1] <= -35 and right[0] - left[0] >= .6]
    if not rear:
        return {"passed": False, "reason": "no_rear_interval"}
    left, right = rear[0]
    # On both visible arcs, allow small head movements but never a reversed turn.
    for segment in ([sign * y for t, y in rows if t <= left[0]], [sign * y for t, y in rows if t >= right[0]]):
        high = -180.
        for y in segment:
            if high - y > 24:
                return {"passed": False, "reason": "reversal"}
            high = max(high, y)
    end = next((t for t, y in rows[j + 1:] if abs(y) <= 20), None)
    if end is None or rows[-1][0] < deadline - .6 or abs(rows[-1][1]) > 20:
        return {"passed": False, "reason": "finish_front"}
    return {"passed": True, "frontAt": end, "rearAt": (left[0] + right[0]) / 2, "firstYaw": angle}


def cut_gate(changes):
    if not changes:
        return {"passed": False}
    typical = median(changes)
    mad = median(abs(c - typical) for c in changes)
    limit = max(18., typical + 10 * mad)
    return {"passed": max(changes) <= limit, "peak": round(max(changes), 2), "limit": round(limit, 2),
            "peakFrame": changes.index(max(changes)) + 1, "samples": len(changes)}


def sync_gate(mouths, energy, fps):
    """Compare the actual audio envelope and usable lips, with one lag step per video frame."""
    motion = np.array(mouths, dtype=np.float64)
    samples = np.asarray(energy, dtype=np.float64)
    best = None
    for shift in sorted(range(-round(fps * .4), round(fps * .4) + 1), key=abs):
        first = max(0, -shift)
        last = min(len(motion), len(samples) - shift)
        if last <= first:
            continue
        a, b = motion[first:last], samples[first + shift:last + shift]
        valid = np.isfinite(a) & np.isfinite(b)
        if valid.sum() < max(8, fps) or a[valid].std() < .002 or b[valid].std() < .0001:
            continue
        confidence = float(np.corrcoef(a[valid], b[valid])[0, 1])
        if best is None or confidence > best[0]:
            best = confidence, shift, int(valid.sum())
    if best is None:
        return {"passed": False, "reason": "insufficient_lips_or_audio"}
    corr, lag, used = best
    return {"passed": abs(lag) <= 2 and corr > .10, "lagFrames": lag, "correlation": round(corr, 3), "samples": used}



def _review_sheet(key, stills):
    """Every half second is next to the same unaltered key. No decorative substitutions."""
    rows = math.ceil(len(stills) / 4)
    sheet = np.full((rows * 220, 4 * (128 + 128 + 10), 3), 255, np.uint8)
    for i, image in enumerate(stills):
        y, x = i // 4 * 220, (i % 4) * 266
        _tile(sheet[y:y + 216, x:x + 128], key)
        _tile(sheet[y:y + 216, x + 130:x + 258], image)
    return sheet


def _check_text(frame, tools, language):
    """Flag confident words. Low-confidence marks, graphics and hardware require visual review."""
    binary = tools.get("tesseract") or shutil.which("tesseract")
    if not binary:
        return None
    result = subprocess.run([binary, "stdin", "stdout", "--psm", "11", "-l", "chi_sim+eng" if language == "zh" else "eng", "tsv"],
                            input=_jpeg(frame), capture_output=True, env={**os.environ, "OMP_THREAD_LIMIT": "1"})
    if result.returncode:
        return None
    for line in result.stdout.decode(errors="replace").splitlines()[1:]:
        values = line.split("\t")
        if len(values) == 12 and float(values[10]) >= 85 and sum(c.isalnum() for c in values[11]) >= 3:
            return True
    return False


def _quality(p, tools, speech, doc, vision, source, head):
    import cv2
    w, h, seconds, fps = source
    reference = cv2.imread(p["reference"], cv2.IMREAD_COLOR)
    key = None if reference is None else vision.feature(reference)
    if key is None:
        raise ValueError("unreadable_front")
    mode, checks, issues = p["mode"], doc["checks"], doc["issueCodes"]
    turn = mode in ("neutral", "acting")
    deadline = 8 if mode == "acting" else 10
    speaking = mode != "neutral" and p.get("speaking", doc["speaking"])
    size = _size(w, h, 960)
    # Use the video timebase for the mouth check and changes between successive frames.
    # Sample angles and identity at the frame nearest each requested instant.
    n = math.ceil(seconds * fps)
    half = {round(i * fps / 2) for i in range(math.ceil(seconds * 2 - .01))}
    fifth = {round(i * fps / 5) for i in range(math.ceil(min(seconds, deadline) * 5))}
    stills, track, changes, scores, samples, mouths, neutral, heights = [], [], [], [], [], [], [], []
    previous = None
    speech_start = 8 if mode == "acting" else 0
    for i, frame in enumerate(_read(tools, p["video"], size, fps, n)):
        t = i / fps
        gray = cv2.resize(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), (128, 96), interpolation=cv2.INTER_AREA)
        if previous is not None:
            changes.append(float(cv2.absdiff(gray, previous).mean()))
        previous = gray
        if i not in half and i not in fifth and not (speaking and t >= speech_start):
            continue
        face = vision.face(frame, i, check_people=i in half)
        if speaking and t >= speech_start:
            mouths.append(face.mouth if face and abs(face.yaw) <= 40 else math.nan)
        if turn and i in fifth:
            track.append((round(t, 4), round(face.yaw, 2) if face else None))
        if face and abs(face.yaw) <= 12 and abs(face.pitch) <= 15 and face.height >= .125 and face.mouth < .04:
            if not turn or t < deadline:
                neutral.append(face)
        if i not in half:
            continue
        stills.append(frame)
        counted = bool(face and abs(face.yaw) <= 35 and abs(face.pitch) <= 25 and face.height >= .125)
        score = vision.score(key, frame) if counted else None
        samples.append({"time": round(t, 4), "counted": counted, "cosine": score, "faceFraction": face.height if face else None})
        if counted:
            scores.append(score)
            heights.append(face.height)
    if len(stills) < math.floor(seconds * 2 - .01) or not stills:
        raise ValueError("incomplete_frame")
    facts = face_gate(mode, scores)
    if facts["counted"]:
        doc["face"] = facts
    if not facts["passed"]:
        issues.append("face_match")
    checks["samples"] = samples
    checks["cut"] = cut_gate(changes)
    if not checks["cut"]["passed"]:
        issues.append("cut")
    if turn:
        checks["yaw"] = track
        checks["turn"] = turn_gate(track, deadline)
        if not checks["turn"]["passed"]:
            issues.append("turn")
    if neutral:
        observed = _shape(neutral)
        difference = {k: abs(observed[k] / head["shape"][k] - 1) for k in RATIOS}
        checks["shape"] = {"observed": observed, "difference": difference, "samples": len(neutral)}
        if max(difference.values()) > .05:
            issues.append("head_shape")
    elif turn:
        issues.append("neutral_front")
    else:
        doc["warnings"].append("No neutral frame for a head-shape reading. Compare the contact sheet by eye.")
    if heights:
        target = float(p.get("head_fraction", 1 / 3))
        checks["framing"] = {"observed": median(heights), "target": target, "samples": len(heights)}
        if abs(median(heights) - target) > .10:
            doc["warnings"].append("The head is framed differently from the brief. Compare the two takes before choosing.")
        if heights[-1] - heights[0] > .05:
            doc["warnings"].append("The camera may move closer. Check the framing at the end.")
    if speaking:
        try:
            audio = speech.decode(p["video"], tools["ffmpeg"], seconds=seconds + .1)
            energy = speech.envelope(audio)
            aligned = [float(np.mean(energy[round((speech_start + j / fps) * 100):
                                            round((speech_start + (j + 1) / fps) * 100)]))
                       for j in range(len(mouths)) if (speech_start + (j + 1) / fps) * 100 <= len(energy)]
            checks["sync"] = sync_gate(mouths, aligned, fps) if aligned else {"passed": False}
        except ValueError:
            checks["sync"] = {"passed": False}
        if not checks["sync"]["passed"]:
            issues.append("sync")
    if turn:
        text = [_check_text(image, tools, doc["language"]) for image in stills[::2]]
        checks["text"] = {"detected": sum(row is True for row in text), "checked": sum(row is not None for row in text)}
        if any(text):
            issues.append("text")
        if None in text:
            doc["warnings"].append("Text detection was incomplete. Inspect every frame for lettering and logos.")
    # The report still includes numbers for a failed take. No rejected imagery leaves this call.
    if issues:
        return
    (OUT / "sheet.jpg").write_bytes(_jpeg(_review_sheet(reference, stills)))
    if turn:
        views = [min(neutral, key=lambda f: abs(f.yaw)).index]
        for sign in (1, -1):
            moment, _ = min(((t, y) for t, y in track if y is not None), key=lambda row: abs(row[1] - sign * 42))
            views.append(round(moment * fps))
        views.append(round(checks["turn"]["rearAt"] * fps))
        order = sorted(views)
        if len(set(views)) != 4:
            raise ValueError("turn")
        captured = dict(zip(order, _read(tools, p["video"], _size(w, h, 1920), fps, 4, select=order)))
        if len(captured) != 4:
            raise ValueError("incomplete_frame")
        (OUT / "views.jpg").write_bytes(_jpeg(grid([captured[index] for index in views])))


REASONS = {
    "disclosure_name": "Use a short display name on one line for the AI label.",
    "duration": "Record a 10–30 second head turn.",
    "post_resolution": "Use a tracked account video at 720p or higher, or upload the original at 1080p.",
    "resolution": "Use your original phone video at 1080p or higher.",
    "take_duration": "The generated clip has the wrong duration. Try another take.",
    "take_framing": "Use a portrait 1080 × 1920 reference take.",
    "incomplete_frame": "Part of the video could not be decoded. Supply the original file.",
    "incomplete_clip": "A three-second clip was incomplete. Supply a continuous head turn.",
    "unreadable_video": "The recording could not be read. Try the original MP4 or MOV file.",
    "multiple_faces": "More than one face appeared. Only you should be in frame.",
    "unreadable_front": "Face the camera directly in good light before you start turning.",
    "insufficient_frames": "Turn slowly under brighter light. We need more sharp views of your face.",
    "neutral_front": "Include a straight-on moment with your mouth closed and your head level.",
    "check_same_person": "Use one continuous recording of yourself without cuts or other people.",
    "face_match": "The face could not be matched reliably against the real front frame. Try another take.",
    "cut": "An abrupt change was detected. Use one continuous shot.",
    "turn": "The turn must start facing front, show both profiles and the back in one direction, then finish facing front.",
    "head_shape": "The jaw, nose or face height differed from your real frames by more than 5%.",
    "sync": "Speech and mouth movement could not be matched within two frames.",
    "text": "Text was detected in the reference. Choose a clean take without lettering or logos.",
    "consent_phrase": "Record the complete consent sentence as shown, without extra words.",
}


def issue_text(code):
    if "_angle_" in code:
        problem, value = code.split("_angle_")
        target = int(value)
        angle = "front view" if not target else f"{abs(target)}° view to your {'left' if target > 0 else 'right'}"
        hint = {"missing": "Pause briefly at this angle.", "pitch": "Keep your chin level.",
                "size": "Move closer.", "blurry_or_cropped": "Use brighter light and keep your head inside the frame."}
        return f"Reshoot the {angle}. {hint[problem]}"
    if code.startswith("check_photo_"):
        return f"Replace photo {code.rsplit('_', 1)[1]} with a sharp picture of only yourself."
    return REASONS.get(code, code)


def run(p, tools, consent, speech, carries):
    record, head = grant(p, consent)
    mode = p["mode"]
    language = p.get("language", "en")
    speaking = head["speaking"] if head else bool(p.get("voice"))
    doc = {"schema": SCHEMA, "mode": mode, "language": language, "passed": False,
           "project": record["project"], "speaking": speaking,
           "issueCodes": [], "warnings": [], "requiresVisualReview": True, "checks": {}}
    if record["schema"] == consent.TRACKED:
        doc.update(authorization=consent.TRACKED, bindingSha256=record["bindingSha256"], attestationSha256=record["sha256"])
    else:
        doc.update(consentSha256=record["sha256"], recordingSha256=record["inputs"]["recording"])
    issues = doc["issueCodes"]
    try:
        label = None
        if "disclosure_name" in p:
            if mode != "talking":
                raise ValueError("disclosure_name")
            label = _label(p["disclosure_name"], p.get("speaking", speaking))
        source = _probe(tools, p["video"])
        width, height, seconds, fps = source
        doc["checks"].update(width=width, height=height, seconds=seconds, fps=fps)
        if mode == "prepare":
            if not 10 <= seconds <= 30:
                issues.append("duration")
        elif (mode == "neutral" and abs(seconds - 10) > .15 or mode == "acting" and abs(seconds - 15) > .15
              or mode == "talking" and not 2.9 <= seconds <= 15.15):
            issues.append("take_duration")
        from_post = mode == "prepare" and record["schema"] == consent.TRACKED and record.get("trackedPost") is True
        if mode == "prepare":
            if min(width, height) < (720 if from_post else 1080):
                issues.append("post_resolution" if from_post else "resolution")
        if mode in ("neutral", "acting") and (width, height) != (1080, 1920):
            issues.append("take_framing")
        if not issues and "recording" in p:
            try:
                heard = speech.transcribe(p["recording"], tools, language)
                if not speech.exact_words(heard["text"], consent_line(language, speaking)):
                    issues.append("consent_phrase")
            except ValueError:
                issues.append("consent_phrase")
        if not issues and mode == "prepare" and p.get("voice"):
            doc["checks"]["voice"] = speech.check_reference(p["voice"], tools["ffmpeg"], tools["ffprobe"],
                                                             tools=tools, recording=p.get("recording"))
        if not issues:
            # A tracked clip can fail framing or angle coverage before its
            # first comparison. The worker startup probe still loads all models.
            vision = Vision(tools, defer_matching=True) if from_post else Vision(tools)
            try:
                if mode == "prepare":
                    _prepare(p, tools, carries, doc, vision, source)
                    if not issues:
                        doc["keySha256"] = consent.sha256_file(OUT / "img1.jpg")
                else:
                    _quality(p, tools, speech, doc, vision, source, head)
            finally:
                vision.mesh.close()
                vision.bodies.close()
            if label and not issues:
                _disclose(p, tools, source, carries, label)
                doc["checks"]["disclosure"] = True
    except ValueError as error:
        issues.append(str(error) or "unreadable_video")
    doc["passed"] = not issues
    doc["issues"] = [issue_text(code)[:240] for code in issues]
    if issues:
        for dest in ("sheet.jpg", "views.jpg", "disclosed.mp4", "clip1.mp4", "clip2.mp4", "clip3.mp4"):
            (OUT / dest).unlink(missing_ok=True)
    (OUT / "report.json").write_text(json.dumps(doc, ensure_ascii=False, allow_nan=False, indent=1) + "\n")
    return doc
