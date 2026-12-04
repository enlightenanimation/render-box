"""Run RF-DETR Small on every PNG in a folder and print the boxes as JSON: {frame file: [{box, score, class_id}, ...]}."""
import glob
import json
import os
import sys

import torch
from PIL import Image
from rfdetr import RFDETRSmall

WEIGHTS = "/opt/tools/models/rf-detr/rf-detr-small.pth"
THRESHOLD = 0.3  # the value the image's own check used

torch.set_num_threads(os.cpu_count() or 1)
model = RFDETRSmall(pretrain_weights=WEIGHTS)
boxes = {}
for path in sorted(glob.glob(os.path.join(sys.argv[1], "f_*.png"))):
    found = model.predict(Image.open(path).convert("RGB"), threshold=THRESHOLD)
    boxes[os.path.basename(path)] = [{"box": [round(float(v), 1) for v in row], "score": round(float(s), 3), "class_id": int(c)}
        for row, s, c in zip(found.xyxy, found.confidence, found.class_id)]
print(json.dumps(boxes))
