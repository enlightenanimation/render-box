# What it runs on, and how fast

The hosted Superdirector Cloud Render Box runs on Microsoft Azure, on CPU machines alone. It has no GPU today, so it
refuses an operation that needs one. Check `render_ops` for each operation’s current worker types. A model or machine
listing does not guarantee capacity.

**The numbers on this page are from an earlier host.** Until 19 December 2026 the service ran on Google Compute Engine,
with GPUs. On 4 December 2026 we ran the same operations on the same inputs and image there, on five kinds of NVIDIA GPU
and on a CPU machine, three times each. The GPU baseline was an NVIDIA L4 on a `g2-standard-16`, the CPU baseline a
16-vCPU `t2d-standard-16`. We have not repeated these runs on Azure, so read them as a comparison of GPUs, not as the
speed or the price of the hosted service now.

The open engine you run yourself uses whatever host you give it; to size one, see
[self-hosting](self-hosting.md#size-the-host).

<img src="media/gpu-benchmark.svg" width="720" alt="Speed against the December 4 L4 baseline (L4 = 1.0): CPU only 0.19, T4 0.66, L4 1.00, A100 40 GB 1.10, H100 80 GB 1.75, RTX PRO 6000 2.64">

## What we found

- **The RTX PRO 6000 is the fastest at every GPU operation**, 2.6 times the L4 over the five operations in the chart.
  On Spot it costs about what the L4 costs per job (0.20¢ against 0.26¢ for the glass scene, 0.85¢ against 0.87¢
  for the voice job); on demand its hour is 3.9 times the L4's, so a job costs about 1.5 times as much.
- **The H100 is 1.75 times the L4 and the A100 40 GB 1.1 times**, at four to seven and two to four times the L4's cost
  per job. On a machine just made, the first Blender call took 290 to 313 seconds on the A100 and 206 on the H100,
  against 15 on the L4. We did not find why: the run kept no Blender log, and the T4 and RTX PRO 6000 lost only 4 to
  7 seconds on theirs.
- **The T4 is two-thirds of the L4's speed and costs no less per job.** Its 16 GB does not hold the upscaler.
- **The L4 costs the least per job of any GPU on demand**, for every GPU operation measured. On Spot, it and the
  RTX PRO 6000 trade places from one operation to the next.
- **Without a GPU**, the 16-vCPU machine is about a fifth of the L4's speed on those five operations, and about an
  eighth (0.13) on the three that are the same arithmetic there (the glass scene, interpolation and tracking): ten
  times slower on the glass scene (141 seconds against 13.9) and nineteen times on interpolation. Background removal, speech to
  text and the libx264 encode run on the CPU on every machine, and there it beats the L4 machine (18.6 seconds
  against 29.2, and 1.8 against 8.4) at the lowest price.

## Seconds per job

The median of runs 2 and 3, and in brackets run 1, the first call on a machine just made (its disk is new, so every
model is read from it for the first time). Every call loads its model again, as a one-shot call does.

| Operation | CPU only | T4 | L4 | A100 40 GB | H100 80 GB | RTX PRO 6000 |
| --- | --- | --- | --- | --- | --- | --- |
| Blender Cycles, our glass scene | 141.1 (144) | 28.4 (35) | 13.9 (14) | 14.8 (313) | 9.5 (206) | 4.2 (10) |
| Blender Cycles, default cube | 9.2 (12) | 12.1 (19) | 8.5 (15) | 10.2 (290) | 6.2 (206) | 3.5 (7) |
| Voice (Qwen3-TTS) | 77.3 (132) | 51.3 (112) | 45.6 (104) | 51.4 (113) | 30.0 (88) | 17.7 (61) |
| Lip sync (MuseTalk) | 170.2 (182) | 47.6 (69) | 35.9 (58) | 33.9 (54) | 23.8 (47) | 17.8 (30) |
| Interpolation (FILM) | 351.0 (353) | 35.0 (36) | 18.5 (19) | 11.5 (12) | 7.1 (8) | 6.1 (7) |
| Upscale (SeedVR2 3B) | GPU only | out of memory | 49.2 (88) | 31.1 (70) | 19.6 (59) | 14.7 (36) |
| Tracking (SAM 2.1) | 69.6 (77) | 41.4 (52) | 29.0 (38) | 25.3 (33) | 15.3 (22) | 11.8 (21) |
| Depth (Video Depth Anything) | 11.8 (12) | 15.9 (16) | 13.4 (14) | 12.3 (13) | 9.1 (10) | 6.0 (6) |
| Background removal (BiRefNet, CPU) | 18.6 (71) | 35.7 (99) | 29.2 (95) | 31.2 (96) | 17.1 (56) | 14.2 (41) |
| Speech to text (whisper.cpp, CPU) | 1.8 (4) | 8.7 (12) | 8.4 (11) | 10.9 (13) | 5.3 (6) | 2.4 (4) |
| H.264 encode, NVENC | GPU only | no encoder | no encoder | no encoder | no encoder | no encoder |
| H.264 encode, libx264 (CPU) | 1.5 (2) | 3.2 (3) | 2.9 (3) | 3.6 (4) | 1.5 (1) | 0.9 (1) |

## Cost per job

The median seconds times the machine's list price per hour in us-central1, in US cents: Spot, then on demand. The
hosted service ran on Spot machines at the time. This counts only the machine while the job runs: not its disk, its start-up,
the time it waits idle, or the network.

| Operation | CPU only | T4 | L4 | A100 40 GB | H100 80 GB | RTX PRO 6000 |
| --- | --- | --- | --- | --- | --- | --- |
| Blender Cycles, our glass scene | 1.59¢ / 2.65¢ | 0.49¢ / 0.88¢ | 0.26¢ / 0.44¢ | 0.91¢ / 1.51¢ | 1.74¢ / 2.93¢ | 0.20¢ / 0.52¢ |
| Blender Cycles, default cube | 0.10¢ / 0.17¢ | 0.21¢ / 0.37¢ | 0.16¢ / 0.27¢ | 0.62¢ / 1.04¢ | 1.13¢ / 1.89¢ | 0.17¢ / 0.44¢ |
| Voice (Qwen3-TTS) | 0.87¢ / 1.45¢ | 0.88¢ / 1.58¢ | 0.87¢ / 1.45¢ | 3.15¢ / 5.25¢ | 5.49¢ / 9.22¢ | 0.85¢ / 2.21¢ |
| Lip sync (MuseTalk) | 1.92¢ / 3.20¢ | 0.82¢ / 1.47¢ | 0.68¢ / 1.14¢ | 2.07¢ / 3.45¢ | 4.35¢ / 7.30¢ | 0.86¢ / 2.23¢ |
| Interpolation (FILM) | 3.95¢ / 6.59¢ | 0.60¢ / 1.08¢ | 0.35¢ / 0.59¢ | 0.70¢ / 1.17¢ | 1.30¢ / 2.18¢ | 0.29¢ / 0.76¢ |
| Upscale (SeedVR2 3B) | GPU only | out of memory | 0.94¢ / 1.57¢ | 1.90¢ / 3.17¢ | 3.59¢ / 6.02¢ | 0.71¢ / 1.84¢ |
| Tracking (SAM 2.1) | 0.78¢ / 1.31¢ | 0.71¢ / 1.28¢ | 0.55¢ / 0.92¢ | 1.55¢ / 2.59¢ | 2.81¢ / 4.71¢ | 0.57¢ / 1.48¢ |
| Depth (Video Depth Anything) | 0.13¢ / 0.22¢ | 0.27¢ / 0.49¢ | 0.26¢ / 0.43¢ | 0.75¢ / 1.26¢ | 1.67¢ / 2.80¢ | 0.29¢ / 0.75¢ |
| Background removal (BiRefNet, CPU) | 0.21¢ / 0.35¢ | 0.61¢ / 1.10¢ | 0.56¢ / 0.93¢ | 1.91¢ / 3.18¢ | 3.13¢ / 5.25¢ | 0.69¢ / 1.78¢ |
| Speech to text (whisper.cpp, CPU) | 0.02¢ / 0.03¢ | 0.15¢ / 0.27¢ | 0.16¢ / 0.27¢ | 0.67¢ / 1.11¢ | 0.97¢ / 1.63¢ | 0.12¢ / 0.30¢ |
| H.264 encode, NVENC | GPU only | no encoder | no encoder | no encoder | no encoder | no encoder |
| H.264 encode, libx264 (CPU) | 0.02¢ / 0.03¢ | 0.05¢ / 0.10¢ | 0.05¢ / 0.09¢ | 0.22¢ / 0.37¢ | 0.27¢ / 0.45¢ | 0.04¢ / 0.12¢ |

| Machine | GPU | vCPUs, memory | Spot, USD an hour | On demand, USD an hour |
| --- | --- | --- | --- | --- |
| `t2d-standard-16` | none | 16 (AMD EPYC Milan), 64 GiB | 0.4056 | 0.6759 |
| `n1-standard-16` + 1 T4 | NVIDIA T4, 16 GB | 16 (Intel Xeon), 60 GiB | 0.6182 | 1.1100 |
| `g2-standard-16` | NVIDIA L4, 24 GB | 16 (Intel Cascade Lake), 64 GiB | 0.6865 | 1.1472 |
| `a2-highgpu-1g` | NVIDIA A100, 40 GB | 12 (Intel Cascade Lake), 85 GiB | 2.2040 | 3.6734 |
| `a3-highgpu-1g` | NVIDIA H100, 80 GB | 26 (Intel Sapphire Rapids), 234 GiB | 6.5876 | 11.0613 (an eighth of `a3-highgpu-8g`) |
| `g4-standard-48` | NVIDIA RTX PRO 6000, 96 GB | 48 (AMD EPYC Turin), 180 GiB | 1.7379 | 4.4999 |

## Memory

Peak memory while each operation ran, the largest on any machine, read every 0.2 seconds. It is what each card held,
not what an operation needs: the reading grows with the card (the upscaler's from 12.4 GiB on the L4 to 13.9 GiB on
the RTX PRO 6000), and on the T4 the upscaler read 14.6 GiB before it ran out of memory. Voice's 19.3 GiB of host memory is on the CPU machine, which runs it in 32-bit floats; on the GPU machines it took 5.3
to 6.0 GiB.

| Operation | Peak GPU memory, largest of any GPU | Peak host memory, largest process |
| --- | --- | --- |
| Blender Cycles, our glass scene | 3.9 GiB | 2.0 GiB |
| Blender Cycles, default cube | 4.0 GiB | 2.7 GiB |
| Voice (Qwen3-TTS) | 8.9 GiB | 19.3 GiB |
| Lip sync (MuseTalk) | 7.3 GiB | 8.3 GiB |
| Interpolation (FILM) | 5.2 GiB | 2.3 GiB |
| Upscale (SeedVR2 3B) | 13.9 GiB | 8.6 GiB |
| Tracking (SAM 2.1) | 2.4 GiB | 3.1 GiB |
| Depth (Video Depth Anything) | 5.5 GiB | 2.0 GiB |
| Background removal (BiRefNet, CPU) | none | 8.1 GiB |
| Speech to text (whisper.cpp, CPU) | none | 0.7 GiB |
| H.264 encode, libx264 (CPU) | none | 1.2 GiB |

## How it was run

- **Machines:** made fresh from the hosted image of that day (NVIDIA driver 580.196, PyTorch 2.14.1 with CUDA 13.0),
  with no address and no service account, and deleted at the end. Spot, as the service ran then, except the L4: the two
  Spot L4s made that afternoon were both reclaimed before they finished, and after that no zone had one, so it ran on
  demand. The same hardware either way.
- **Operations:** each called the way the engine calls it, with the same interpreter, worker script and settings, in
  a fresh folder, three times in a row.
- **Inputs, all ours:** a 5-second 720×720 clip that cross-fades three close-up frames of a face from one of our own
  generated films, built on each machine by the same FFmpeg command; a 4.1-second spoken line made with a synthetic
  voice; a Blender scene of 64 glass and metal spheres (12 bounces, 256 samples, no adaptive sampling, no denoiser)
  and Blender's default cube; FFmpeg's test pattern for the encode.
- **Measured:** wall seconds, the GPU memory in use (read every 0.2 seconds), and the largest process's peak memory.
- **Checked:** each run prints the SHA-256 of every input. The frames, the spoken line, the still picture, the
  Blender scene and the voice script were the same bytes on every machine. The face clip was not: the CPU and T4
  machines, the two whose processors lack AVX-512, built one whose bytes differ from the other four's, from the same
  command and settings.

## Not measured

- **The hardware encoder (NVENC).** The image of that day did not carry NVIDIA's encode library, so no GPU could open it;
  the CPU encode of the same 300 frames of 1080p took one to four seconds.
- **The upscaler on a T4:** SeedVR2 3B ran out of the T4's 16 GB. It does not run on a CPU by design.
- **A100 80 GB, and on-demand H100 and RTX PRO 6000:** these need a quota we do not have. The H100 and the
  RTX PRO 6000 ran on Spot instead; the price table gives both rates.
- **H200, B200 and larger:** Google offers them only as eight-GPU machines, larger than one call needs.
- **V100, P100 and P4:** the image's CUDA 13 needs a Turing GPU or newer.
- **Not the same work on a CPU:** depth reads a smaller picture on a CPU (280 pixels instead of 518), so its CPU time
  is not comparable, and voice and lip sync run in 32-bit floats on a CPU and 16-bit on a GPU. The T4 has no native
  bfloat16 arithmetic, which voice uses on a GPU.
- **The host CPU differs by machine.** Background removal and speech to text run on the CPU on every machine, and
  the CPU side of every operation (decoding, encoding, loading a model) runs on the host too, so each GPU column also
  measures its machine's processor.
- **Warm sessions, longer clips, batches, several GPUs at once, and how long a machine takes to make** (about 40 to
  210 seconds from the request to the start-up script on this day) are not in these numbers.
- **One machine of each kind.** Each kind ran in us-central1, on one machine for the operations and a second for the
  glass scene (the L4 ran both on one). Another L4, run earlier that day and cut short, was between 0 and 11 percent
  slower on the same operations, so read small differences as noise.

## Repeat it

The scripts that made these numbers, and their inputs, belong to the hosted service's earlier deployment (they make
machines in a Google Cloud project) and are not part of this repository; these are the commands we ran. Each makes one machine of
one kind, runs every operation three times, reads the results from the machine's serial port and deletes the machine.
The second line is the separate glass-scene round, on a new machine; without it the first line runs the glass scene
on the same machine, after the default cube.

```bash
bash live/gpu_bench/gpu_bench.sh l4        # also: cpu, t4, a100, h100, rtx6000
BENCH_TAG=b- BENCH_OPS=blender_heavy bash live/gpu_bench/gpu_bench.sh a100
python3 live/gpu_bench/aggregate.py --matrix
python3 live/gpu_bench/chart.py "${TMPDIR:-/tmp}/render-gpu-bench/results.json" docs/media/gpu-benchmark.svg
```
