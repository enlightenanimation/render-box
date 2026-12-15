# Smallest useful "Screen or sign replacement": follow a flat screen through a clip and put an
# insert on it. Runs in sandbox.run (Python with OpenCV and NumPy, CPU). Written, not run.
# Inputs: frames/frame_%04d.png (from video.frames), insert/frame_%04d.png (from web.capture then
# video.frames), corners.json: the screen's four corners on frame 1, clockwise from top-left.
# Optional: mattes/frame_%04d.png, white where a finger or object covers the screen (video.segment).
# Outputs: out/frame_%04d.png, out/track.json (corners per frame and a drift score), out/check_%04d.png.
import cv2, json, glob, os
import numpy as np

frames = sorted(glob.glob("frames/frame_*.png"))
inserts = sorted(glob.glob("insert/frame_*.png"))
corners0 = np.float32(json.load(open("corners.json")))          # shape (4, 2)
os.makedirs("out", exist_ok=True)

BLACK_LIFT = 0.04      # a screen that is "off" is never pure black on camera
GLARE_KEEP = 0.2       # how much of the real screen's reflection to keep over the insert
FEATHER = 3            # soft edge of the insert, in pixels

first = cv2.imread(frames[0])
h, w = first.shape[:2]
gray0 = cv2.cvtColor(first, cv2.COLOR_BGR2GRAY)

# Track the bezel and surroundings, not the blank screen: take features in a ring around the quad.
ring = np.zeros((h, w), np.uint8)
grow = cv2.convexHull((corners0 + (corners0 - corners0.mean(0)) * 0.25).astype(np.int32))
cv2.fillConvexPoly(ring, grow, 255)
cv2.fillConvexPoly(ring, (corners0 + (corners0.mean(0) - corners0) * 0.1).astype(np.int32), 0)
orb = cv2.ORB_create(nfeatures=2000)
kp0, des0 = orb.detectAndCompute(gray0, ring)
matcher = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)

def to_linear(img8):           # display-referred 8-bit to roughly linear light
    return np.power(img8.astype(np.float32) / 255.0, 2.2)

def to_display(lin):
    return (np.power(np.clip(lin, 0, 1), 1 / 2.2) * 255.0 + 0.5).astype(np.uint8)

track, worst = [], 0.0
H_prev = np.eye(3, dtype=np.float32)
for i, path in enumerate(frames):
    frame = cv2.imread(path)
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Homography from frame 1 to this frame, always matched against frame 1 so errors do not pile up.
    kp, des = orb.detectAndCompute(gray, None)
    H = H_prev
    if des is not None and len(kp) >= 8:
        m = matcher.match(des0, des)
        if len(m) >= 8:
            src = np.float32([kp0[x.queryIdx].pt for x in m]).reshape(-1, 1, 2)
            dst = np.float32([kp[x.trainIdx].pt for x in m]).reshape(-1, 1, 2)
            Hn, inl = cv2.findHomography(src, dst, cv2.RANSAC, 2.0)
            if Hn is not None and inl is not None and inl.sum() >= 8:
                H = Hn.astype(np.float32)
    H_prev = H
    quad = cv2.perspectiveTransform(corners0.reshape(-1, 1, 2), H).reshape(4, 2)

    # Drift check: warp this frame back by the inverse track; the screen ring should match frame 1.
    back = cv2.warpPerspective(gray, np.linalg.inv(H), (w, h))
    drift = float(cv2.absdiff(back, gray0)[ring > 0].mean())
    worst = max(worst, drift)
    track.append({"frame": i + 1, "corners": quad.tolist(), "drift": drift})
    if i % 12 == 0:
        cv2.imwrite("out/check_%04d.png" % (i + 1), back)

    # Warp the insert into the quad.
    ins = cv2.imread(inserts[min(i, len(inserts) - 1)])
    ih, iw = ins.shape[:2]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [iw, 0], [iw, ih], [0, ih]]), np.float32(quad))
    warped = cv2.warpPerspective(ins, M, (w, h), flags=cv2.INTER_AREA)
    alpha = np.zeros((h, w), np.float32)
    cv2.fillConvexPoly(alpha, quad.astype(np.int32), 1.0)
    alpha = cv2.GaussianBlur(alpha, (0, 0), FEATHER)

    # Things in front of the screen stay in front.
    mpath = "mattes/frame_%04d.png" % (i + 1)
    if os.path.exists(mpath):
        fg = cv2.imread(mpath, cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255.0
        alpha *= 1.0 - cv2.GaussianBlur(fg, (0, 0), 1.5)

    # Composite in linear light: lifted blacks, then the real glare back on top (screen blend).
    plate = to_linear(frame)
    lit = to_linear(warped) * (1.0 - BLACK_LIFT) + BLACK_LIFT
    glare = plate * GLARE_KEEP
    lit = 1.0 - (1.0 - lit) * (1.0 - glare)
    a = alpha[..., None]
    cv2.imwrite("out/frame_%04d.png" % (i + 1), to_display(plate * (1.0 - a) + lit * a))

json.dump({"worst_drift": worst, "frames": track}, open("out/track.json", "w"))
