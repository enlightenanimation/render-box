# post_video.py <out.mkv> <part.mkv>...: the lens and the film on every frame of a shot, the same pass as the look test's
# post.py (a little bloom round the tubes, lateral colour at the edges, a vignette, fine grain strongest in the mid-tones),
# with fresh grain each frame. Parts are decoded in order, processed on every core, and encoded as one near-lossless file.
import sys, subprocess, os
import numpy as np
from multiprocessing import Pool

out, parts = sys.argv[1], sys.argv[2:]
W, H = 1920, 1080


def blur(x, sig):
    p = int(3 * sig) + 1
    xp = np.pad(x, ((p, p), (p, p), (0, 0)), mode='reflect')
    h, w = xp.shape[:2]
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.rfftfreq(w)[None, :]
    g = np.exp(-2 * (np.pi * sig) ** 2 * (fx * fx + fy * fy))
    o = np.stack([np.fft.irfft2(np.fft.rfft2(xp[..., c]) * g, s=(h, w)) for c in range(xp.shape[2])], -1)
    return o[p:p + H, p:p + W]


yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
cy, cx = (H - 1) / 2, (W - 1) / 2


def sampler(k):
    sy, sx = cy + (yy - cy) / k, cx + (xx - cx) / k
    y0, x0 = np.clip(np.floor(sy).astype(int), 0, H - 2), np.clip(np.floor(sx).astype(int), 0, W - 2)
    fy, fx = np.clip(sy - y0, 0, 1), np.clip(sx - x0, 0, 1)
    return y0, x0, fy, fx


SR, SB = sampler(1.0011), sampler(0.9989)
r = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (W / 2))
VIG = (1 - 0.22 * r ** 2.4)[..., None]


def sample(ch, s):
    y0, x0, fy, fx = s
    return ch[y0, x0] * (1 - fy) * (1 - fx) + ch[y0 + 1, x0] * fy * (1 - fx) + ch[y0, x0 + 1] * (1 - fy) * fx + ch[y0 + 1, x0 + 1] * fy * fx


def post(args):
    i, buf = args
    a = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float64) / 255.0
    lin = a ** 2.2
    lum = lin @ np.array([0.2126, 0.7152, 0.0722])
    hi = lin * np.clip((lum - 0.55) / 0.45, 0, 1)[..., None]
    lin = lin + 0.10 * blur(hi, 3) + 0.07 * blur(hi, 22)
    lin[..., 0] = sample(lin[..., 0], SR)
    lin[..., 2] = sample(lin[..., 2], SB)
    lin *= VIG
    d = np.clip(lin, 0, 1) ** (1 / 2.2)
    rng = np.random.default_rng(1000 + i * 7919 + SEED)
    n = rng.normal(0, 1, (H, W, 1)) * 0.8 + rng.normal(0, 1, (H, W, 3)) * 0.25
    n = blur(n, 0.6)
    n /= n.std()
    m = 4 * d * (1 - d) * 0.8 + 0.2
    d = np.clip(d + n * m * 0.016, 0, 1)
    return (d * 255 + 0.5).astype(np.uint8).tobytes()


SEED = sum(map(ord, os.path.basename(out))) % 997
if __name__ == '__main__':
    lst = 'parts.txt'
    with open(lst, 'w') as fh:
        for p in parts:
            fh.write("file '%s'\n" % os.path.abspath(p))
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', '24', '-i', '-',
                            '-c:v', 'libx264', '-preset', 'slow', '-crf', '8', '-pix_fmt', 'yuv444p', out], stdin=subprocess.PIPE)
    fs = W * H * 3

    def frames():
        i = 0
        while True:
            b = dec.stdout.read(fs)
            if len(b) < fs:
                return
            yield i, b
            i += 1

    n = 0
    with Pool(max(2, os.cpu_count() - 1)) as pool:
        for o in pool.imap(post, frames(), chunksize=2):
            enc.stdin.write(o)
            n += 1
    enc.stdin.close()
    enc.wait()
    dec.wait()
    print('POST', out, n, 'frames', flush=True)
