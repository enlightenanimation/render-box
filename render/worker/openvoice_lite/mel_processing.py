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
# Taken from https://github.com/myshell-ai/OpenVoice, openvoice/mel_processing.py at commit
# 74a1d147b17a8c3092dd5430504bd83ef6c7eb23.
# Kept: spectrogram_torch, the linear magnitude spectrogram both the reference encoder and the converter read.
# Changed: torch.stft is asked for a complex result (return_complex=True) and the magnitude is taken from its real and
# imaginary parts, the same sqrt(re^2 + im^2 + 1e-6) upstream computes from the deprecated real-pair layout; the
# out-of-range print is gone. The Hann window is built per call rather than cached in a module global.
# Dropped: the mel filterbank functions (they import librosa.filters and are only used in training) and the
# convolutional STFT check.
"""The linear spectrogram the OpenVoice converter reads."""
import torch


def spectrogram_torch(y: torch.Tensor, n_fft: int, sampling_rate: int, hop_size: int, win_size: int,
                      center: bool = False) -> torch.Tensor:
    """``[batch, n_fft // 2 + 1, frames]`` magnitudes of ``y`` (``[batch, samples]``, floats in [-1, 1]).

    The signal is reflect-padded by ``(n_fft - hop_size) / 2`` on each side and framed without centring, so a signal of
    ``n`` samples gives ``(n + n_fft - hop_size - n_fft) // hop_size + 1`` frames: ``n // hop_size`` for the V2 config's
    1024 / 256. ``sampling_rate`` is unused, as upstream."""
    del sampling_rate
    window = torch.hann_window(win_size, dtype=y.dtype, device=y.device)
    pad = int((n_fft - hop_size) / 2)
    y = torch.nn.functional.pad(y.unsqueeze(1), (pad, pad), mode="reflect").squeeze(1)
    spec = torch.stft(y, n_fft, hop_length=hop_size, win_length=win_size, window=window, center=center,
                      pad_mode="reflect", normalized=False, onesided=True, return_complex=True)
    return torch.sqrt(spec.real.pow(2) + spec.imag.pow(2) + 1e-6)
