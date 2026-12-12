# video.face_match

Render Box operation · `op:video.face_match`

Measures whether a clip or picture (subject) shows the face of a reference clip or picture: YuNet (MIT) and SFace (Apache-2.0), on CPU.

- Source: ops.py (OPS['video.face_match'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: character likeness, face matching, facial identity consistency, human identity alignment, identity alignment, identity drift, same person across shots, video.face_match, 人脸一致性, 身份对齐

## Guidance

Measures whether a clip or picture (subject) shows the face of a reference clip or picture: YuNet (MIT) and SFace (Apache-2.0), on CPU. Writes out/report.json: a cosine for a still every every_s seconds (default 1, at most max_stills, default 120), the median and the worst. The same person is 0.363 and above by SFace's own figure. The largest face of each still is read. A measure for a casting or a continuity check, never proof of who a person is; read the render-box-identity skill before using a real person's face. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. It writes only reports and metrics, never world source; a report kept in a world belongs to the version it read. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [sface-2021dec](../tool/sface-2021dec.md) (`tool:sface-2021dec`): ops.py row video.face_match: its guidance names SFace
- uses [yunet-2023mar](../tool/yunet-2023mar.md) (`tool:yunet-2023mar`): ops.py row video.face_match: its guidance names YuNet

## Linked from

- [render-box-identity](../skill/render-box-identity.md) (`skill:render-box-identity`) uses this
- [render-studio-shots](../skill/render-studio-shots.md) (`skill:render-studio-shots`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [YuNet](https://link.springer.com/article/10.1007/s11633-023-1423-y) · Reviewed 2026-12-12 · video.face_match uses YuNet to locate the largest face in each sampled image before SFace comparison. Check the selected faces and use approved material.
  **Limit** · A larger bystander can displace the intended subject. Crop to one approved face before comparing, and treat the result as a continuity aid.
- [SFace](https://arxiv.org/pdf/2205.12010) · Reviewed 2026-12-12 · video.face_match — Use aligned crops to compare approved views for continuity. Review multiple frames and angles.
  **Limit** · The research network and split cannot set a threshold for a different checkpoint or prove identity. A score does not establish consent.
