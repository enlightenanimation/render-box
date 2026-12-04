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
# Taken from https://github.com/myshell-ai/OpenVoice, openvoice/commons.py at commit
# 74a1d147b17a8c3092dd5430504bd83ef6c7eb23.
# Kept: get_padding, sequence_mask, fused_add_tanh_sigmoid_multiply (the three the converter calls).
# Changed: fused_add_tanh_sigmoid_multiply is a plain function (upstream decorates it with torch.jit.script; TorchScript
# is deprecated and the eager function computes the same values) and takes the channel count as an int.
# Dropped: the training and text-to-speech helpers (KL divergence, slicing, timing signals, generate_path).
"""Small tensor helpers shared by the converter's modules."""
import torch


def get_padding(kernel_size: int, dilation: int = 1) -> int:
    """The padding that keeps a stride-1 dilated convolution's output as long as its input."""
    return int((kernel_size * dilation - dilation) / 2)


def sequence_mask(length: torch.Tensor, max_length: int | None = None) -> torch.Tensor:
    """``[batch, max_length]`` booleans, True for the first ``length[b]`` positions of each row."""
    if max_length is None:
        max_length = int(length.max())
    x = torch.arange(max_length, dtype=length.dtype, device=length.device)
    return x.unsqueeze(0) < length.unsqueeze(1)


def fused_add_tanh_sigmoid_multiply(input_a: torch.Tensor, input_b: torch.Tensor, n_channels: int) -> torch.Tensor:
    """WaveNet's gated activation: tanh of the first ``n_channels`` channels times sigmoid of the rest."""
    in_act = input_a + input_b
    t_act = torch.tanh(in_act[:, :n_channels, :])
    s_act = torch.sigmoid(in_act[:, n_channels:, :])
    return t_act * s_act
