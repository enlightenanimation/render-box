# Copyright 2024 MyShell.ai
# SPDX-License-Identifier: MIT
#
# Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated
# documentation files (the "Software"), to deal in the Software without restriction, including without limitation the
# rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit
# persons to whom the Software is furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all copies or substantial portions of the
# Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE
# WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR
# COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR
# OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
#
# Package marker written for this vendoring; the modules beside it are taken from
# https://github.com/myshell-ai/OpenVoice at commit 74a1d147b17a8c3092dd5430504bd83ef6c7eb23.
"""A minimal, inference-only copy of OpenVoice V2's tone colour converter (MIT), for ``worker/voice_convert.py``.

What is here: ``commons.py``, ``modules.py``, ``models.py`` and ``mel_processing.py``, cut down to the path
``api.ToneColorConverter.extract_se`` and ``.convert`` run (the reference encoder, the posterior encoder, the flow and
the HiFi-GAN decoder), each file naming what it kept, changed and dropped. What is not: text-to-speech (the text
encoder, duration predictors, ``attentions.py``, ``transforms.py``, the text front end), training, librosa (resampling
and loading live in ``voice_convert.py``, in numpy) and the WavMark watermark, which upstream adds after conversion
when ``enable_watermark`` is on; this copy never loads or applies it. The weights are not here: the checkpoint and its
``config.json`` are pinned by sha256 in ``voice_convert.py`` and installed into the image beside the other models.
Importing this package imports torch.
"""
from .mel_processing import spectrogram_torch
from .models import SynthesizerTrn, build_converter, fold_weight_norm

__all__ = ["SynthesizerTrn", "build_converter", "fold_weight_norm", "spectrogram_torch"]
