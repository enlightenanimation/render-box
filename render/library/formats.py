"""File formats the render library knows: the media type each lower-case extension is served with.

Its own module, standard library only, because the ingest worker runs in a sandbox that holds only ``library/``.
"""
from __future__ import annotations

MEDIA_TYPES: dict[str, str] = {
    "wav": "audio/wav", "ogg": "audio/ogg", "oga": "audio/ogg", "flac": "audio/flac", "mp3": "audio/mpeg",
    "aif": "audio/aiff", "aiff": "audio/aiff", "opus": "audio/opus", "m4a": "audio/mp4",
    "png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "webp": "image/webp", "gif": "image/gif",
    "svg": "image/svg+xml", "exr": "image/x-exr", "hdr": "image/vnd.radiance", "avif": "image/avif",
    "tif": "image/tiff", "tiff": "image/tiff", "apng": "image/apng",
    "mp4": "video/mp4", "mov": "video/quicktime", "webm": "video/webm", "m4v": "video/mp4",
    "json": "application/json", "lottie": "application/zip", "html": "text/html", "css": "text/css",
    "js": "text/javascript", "mjs": "text/javascript", "jsx": "text/javascript", "ts": "text/x-typescript",
    "tsx": "text/x-typescript", "glsl": "text/x-glsl", "frag": "text/x-glsl", "vert": "text/x-glsl",
    "py": "text/x-python", "txt": "text/plain", "md": "text/markdown",
    "ttf": "font/ttf", "otf": "font/otf", "woff": "font/woff", "woff2": "font/woff2",
    "glb": "model/gltf-binary", "gltf": "model/gltf+json", "bin": "application/octet-stream",
    "fbx": "application/octet-stream", "obj": "model/obj", "mtl": "model/mtl", "stl": "model/stl",
    "usdz": "model/vnd.usdz+zip", "blend": "application/x-blender", "bvh": "application/octet-stream",
    "cube": "text/plain",
}
