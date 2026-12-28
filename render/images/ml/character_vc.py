"""Prepare the two hash-locked inference packages in a private import directory on the GPU image.

The Nano voice_clone installation stays intact. The upstream VC wheel eagerly imports
three TTS implementations, and Enhance imports DeepSpeed, its training code and the
training plotter even for inference. Omit these imports and training displays only.
A changed upstream source must fail this build rather than silently running other code.
"""
from pathlib import Path
import sys


def prepare(folder: Path) -> None:
    def edit(name: str, *edits: tuple[str, str]) -> None:
        path = folder / name
        body = path.read_text()
        for before, after in edits:
            if body.count(before) != 1:
                raise RuntimeError("Unexpected package contents in " + name)
            body = body.replace(before, after)
        compile(body, str(path), "exec")
        path.write_text(body)

    edit("chatterbox/__init__.py", ("from .tts import ChatterboxTTS", ""),
         ("from .mtl_tts import ChatterboxMultilingualTTS, SUPPORTED_LANGUAGES", ""))
    edit("resemble_enhance/denoiser/inference.py",
         ("from .train import Denoiser, HParams", "from .denoiser import Denoiser, HParams"))
    edit("resemble_enhance/enhancer/inference.py",
         ("from .train import Enhancer, HParams", "from .enhancer import Enhancer, HParams"),
         # DeepSpeed metadata is present alongside tensors. This path is the checksum-
         # verified worker weight directory and cannot be supplied in a call's params.
         ('torch.load(path, map_location="cpu")', 'torch.load(path, map_location="cpu", weights_only=False)'))
    edit("resemble_enhance/enhancer/enhancer.py",
         ("import pandas as pd", ""), ("from ..utils.distributed import global_leader_only", ""),
         ("from ..utils.train_loop import TrainLoop", ""), ("    @global_leader_only\n", ""),
         ('        logger.info(f"{self.summarize()}")', ""),
         ("                self._visualize(x_mel_original, x_mel_denoised)", ""))
    edit("resemble_enhance/hparams.py",
         ("from rich.console import Console", ""), ("from rich.panel import Panel", ""),
         ("from rich.table import Table", ""), ("console = Console()", ""))


if __name__ == "__main__":
    prepare(Path(sys.argv[1]))
