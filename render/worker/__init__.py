"""What runs inside a render worker: the launcher, the driver and the core tools' command builders.

``worker_launch.sh`` starts the worker driver, ``render_worker.py``. Optional operation packs supply their
commands and image files under ``/opt/render/packs/``. ``ops_gpu.py`` holds the GPU tier's command builders and the
LGPL FFmpeg allowlist; ``ops_cpu.py`` holds the CPU tool ops' builders (``ffmpeg.run``, ``blender.preview``), which
refuse what needs a GPU and then apply that same allowlist.
"""
