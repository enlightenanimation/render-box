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
# Taken from https://github.com/myshell-ai/OpenVoice, openvoice/models.py at commit
# 74a1d147b17a8c3092dd5430504bd83ef6c7eb23 (itself built on VITS, MIT, Copyright (c) 2021 Jaehyeon Kim: its notice
# is in LICENSE-VITS beside this file).
# Kept: PosteriorEncoder, Generator, ReferenceEncoder, ResidualCouplingBlock and SynthesizerTrn's voice_conversion,
# the tone colour converter path of api.ToneColorConverter.
# Changed: SynthesizerTrn is built only in voice-conversion mode (n_speakers == 0: a reference encoder, no text
# encoder, duration predictors or speaker table) and refuses any other config. Weight normalisation is folded into
# plain weights when the checkpoint loads (fold_weight_norm) instead of wrapping layers with
# torch.nn.utils.weight_norm, so the layers are plain convolutions. PosteriorEncoder takes an optional
# torch.Generator so the converter's one random draw (the posterior sample scaled by tau) can be seeded and a call is
# repeatable. Generator.remove_weight_norm, init_weights and the debug print are gone.
# Dropped: TextEncoder, DurationPredictor, StochasticDurationPredictor and SynthesizerTrn.infer (text-to-speech).
"""OpenVoice V2's tone colour converter, inference only."""
import torch
from torch import nn
from torch.nn import Conv1d, ConvTranspose1d
from torch.nn import functional as F

from . import commons, modules


class PosteriorEncoder(nn.Module):
    """Linear spectrogram to the latent ``z`` (192 channels a frame), a sample around the predicted mean."""

    def __init__(self, in_channels, out_channels, hidden_channels, kernel_size, dilation_rate, n_layers,
                 gin_channels=0):
        super().__init__()
        self.in_channels = in_channels
        self.out_channels = out_channels
        self.hidden_channels = hidden_channels
        self.kernel_size = kernel_size
        self.dilation_rate = dilation_rate
        self.n_layers = n_layers
        self.gin_channels = gin_channels

        self.pre = nn.Conv1d(in_channels, hidden_channels, 1)
        self.enc = modules.WN(hidden_channels, kernel_size, dilation_rate, n_layers, gin_channels=gin_channels)
        self.proj = nn.Conv1d(hidden_channels, out_channels * 2, 1)

    def forward(self, x, x_lengths, g=None, tau=1.0, generator=None):
        x_mask = torch.unsqueeze(commons.sequence_mask(x_lengths, x.size(2)), 1).to(x.dtype)
        x = self.pre(x) * x_mask
        x = self.enc(x, x_mask, g=g)
        stats = self.proj(x) * x_mask
        m, logs = torch.split(stats, self.out_channels, dim=1)
        noise = torch.randn(m.shape, generator=generator, dtype=m.dtype, device=m.device)
        z = (m + noise * tau * torch.exp(logs)) * x_mask
        return z, m, logs, x_mask


class Generator(nn.Module):
    """HiFi-GAN decoder: latent frames to a waveform, 256 samples a frame for the V2 config (8 * 8 * 2 * 2)."""

    def __init__(self, initial_channel, resblock, resblock_kernel_sizes, resblock_dilation_sizes, upsample_rates,
                 upsample_initial_channel, upsample_kernel_sizes, gin_channels=0):
        super().__init__()
        self.num_kernels = len(resblock_kernel_sizes)
        self.num_upsamples = len(upsample_rates)
        self.conv_pre = Conv1d(initial_channel, upsample_initial_channel, 7, 1, padding=3)
        block = modules.ResBlock1 if resblock == "1" else modules.ResBlock2

        self.ups = nn.ModuleList()
        for i, (u, k) in enumerate(zip(upsample_rates, upsample_kernel_sizes)):
            self.ups.append(ConvTranspose1d(upsample_initial_channel // (2 ** i),
                                            upsample_initial_channel // (2 ** (i + 1)), k, u, padding=(k - u) // 2))

        self.resblocks = nn.ModuleList()
        ch = upsample_initial_channel
        for i in range(len(self.ups)):
            ch = upsample_initial_channel // (2 ** (i + 1))
            for k, d in zip(resblock_kernel_sizes, resblock_dilation_sizes):
                self.resblocks.append(block(ch, k, d))

        self.conv_post = Conv1d(ch, 1, 7, 1, padding=3, bias=False)
        if gin_channels != 0:
            self.cond = nn.Conv1d(gin_channels, upsample_initial_channel, 1)

    def forward(self, x, g=None):
        x = self.conv_pre(x)
        if g is not None:
            x = x + self.cond(g)
        for i in range(self.num_upsamples):
            x = F.leaky_relu(x, modules.LRELU_SLOPE)
            x = self.ups[i](x)
            xs = None
            for j in range(self.num_kernels):
                y = self.resblocks[i * self.num_kernels + j](x)
                xs = y if xs is None else xs + y
            x = xs / self.num_kernels
        x = F.leaky_relu(x)
        x = self.conv_post(x)
        return torch.tanh(x)


class ReferenceEncoder(nn.Module):
    """Spectrogram ``[N, frames, n_freqs]`` to one speaker vector ``[N, gin_channels]`` (the tone colour embedding):
    six stride-2 convolutions, a GRU over time, its last state projected."""

    def __init__(self, spec_channels, gin_channels=0, layernorm=True):
        super().__init__()
        self.spec_channels = spec_channels
        ref_enc_filters = [32, 32, 64, 64, 128, 128]
        k = len(ref_enc_filters)
        filters = [1] + ref_enc_filters
        self.convs = nn.ModuleList([
            nn.Conv2d(in_channels=filters[i], out_channels=filters[i + 1], kernel_size=(3, 3), stride=(2, 2),
                      padding=(1, 1))
            for i in range(k)])
        out_channels = self.calculate_channels(spec_channels, 3, 2, 1, k)
        self.gru = nn.GRU(input_size=ref_enc_filters[-1] * out_channels, hidden_size=256 // 2, batch_first=True)
        self.proj = nn.Linear(128, gin_channels)
        self.layernorm = nn.LayerNorm(self.spec_channels) if layernorm else None

    def forward(self, inputs, mask=None):
        n = inputs.size(0)
        out = inputs.view(n, 1, -1, self.spec_channels)  # [N, 1, Ty, n_freqs]
        if self.layernorm is not None:
            out = self.layernorm(out)
        for conv in self.convs:
            out = F.relu(conv(out))  # [N, 128, Ty // 2^K, n_freqs // 2^K]
        out = out.transpose(1, 2)  # [N, Ty // 2^K, 128, n_freqs // 2^K]
        t, n = out.size(1), out.size(0)
        out = out.contiguous().view(n, t, -1)
        self.gru.flatten_parameters()
        _, out = self.gru(out)  # [1, N, 128]
        return self.proj(out.squeeze(0))

    @staticmethod
    def calculate_channels(length, kernel_size, stride, pad, n_convs):
        for _ in range(n_convs):
            length = (length - kernel_size + 2 * pad) // stride + 1
        return length


class ResidualCouplingBlock(nn.Module):
    """The normalising flow between the posterior latent and the speaker-independent prior space."""

    def __init__(self, channels, hidden_channels, kernel_size, dilation_rate, n_layers, n_flows=4, gin_channels=0):
        super().__init__()
        self.channels = channels
        self.hidden_channels = hidden_channels
        self.kernel_size = kernel_size
        self.dilation_rate = dilation_rate
        self.n_layers = n_layers
        self.n_flows = n_flows
        self.gin_channels = gin_channels
        self.flows = nn.ModuleList()
        for _ in range(n_flows):
            self.flows.append(modules.ResidualCouplingLayer(channels, hidden_channels, kernel_size, dilation_rate,
                                                            n_layers, gin_channels=gin_channels, mean_only=True))
            self.flows.append(modules.Flip())

    def forward(self, x, x_mask, g=None, reverse=False):
        if not reverse:
            for flow in self.flows:
                x, _ = flow(x, x_mask, g=g, reverse=reverse)
        else:
            for flow in reversed(self.flows):
                x = flow(x, x_mask, g=g, reverse=reverse)
        return x


class SynthesizerTrn(nn.Module):
    """The converter: ``enc_q`` (posterior), ``flow``, ``dec`` (HiFi-GAN) and ``ref_enc`` (speaker embedding)."""

    def __init__(self, spec_channels, inter_channels, hidden_channels, resblock, resblock_kernel_sizes,
                 resblock_dilation_sizes, upsample_rates, upsample_initial_channel, upsample_kernel_sizes,
                 n_speakers=0, gin_channels=256, zero_g=False, **unused):
        super().__init__()
        if n_speakers != 0:
            raise ValueError("openvoice_lite builds only the tone colour converter (n_speakers 0)")
        self.dec = Generator(inter_channels, resblock, resblock_kernel_sizes, resblock_dilation_sizes, upsample_rates,
                             upsample_initial_channel, upsample_kernel_sizes, gin_channels=gin_channels)
        self.enc_q = PosteriorEncoder(spec_channels, inter_channels, hidden_channels, 5, 1, 16,
                                      gin_channels=gin_channels)
        self.flow = ResidualCouplingBlock(inter_channels, hidden_channels, 5, 1, 4, gin_channels=gin_channels)
        self.ref_enc = ReferenceEncoder(spec_channels, gin_channels)
        self.n_speakers = n_speakers
        # V2 (zero_g true): the posterior encoder and the decoder see a zero speaker vector; only the flow is
        # conditioned, so identity moves through the flow alone.
        self.zero_g = zero_g

    def voice_conversion(self, y, y_lengths, sid_src, sid_tgt, tau=1.0, generator=None):
        g_src, g_tgt = sid_src, sid_tgt
        z, _, _, y_mask = self.enc_q(y, y_lengths, g=torch.zeros_like(g_src) if self.zero_g else g_src, tau=tau,
                                     generator=generator)
        z_p = self.flow(z, y_mask, g=g_src)
        z_hat = self.flow(z_p, y_mask, g=g_tgt, reverse=True)
        o_hat = self.dec(z_hat * y_mask, g=torch.zeros_like(g_tgt) if self.zero_g else g_tgt)
        return o_hat, y_mask, (z, z_p, z_hat)


def fold_weight_norm(state: dict) -> dict:
    """A state dict with every weight-normed pair ``<name>.weight_g`` / ``<name>.weight_v`` replaced by
    ``<name>.weight = g * v / ||v||``, the norm over every dimension but the first. That is
    ``torch.nn.utils.weight_norm``'s default ``dim=0`` for Conv1d, Conv2d and ConvTranspose1d alike, and what
    upstream's ``remove_weight_norm`` leaves in the layer."""
    folded = {}
    for key, value in state.items():
        if key.endswith(".weight_v"):
            continue
        if key.endswith(".weight_g"):
            stem = key[: -len("_g")]
            v = state[stem + "_v"]
            norm = v.flatten(1).norm(dim=1).view(-1, *([1] * (v.dim() - 1)))
            folded[stem] = v * (value / norm)
        else:
            folded[key] = value
    return folded


def build_converter(model_config: dict, data_config: dict) -> SynthesizerTrn:
    """The converter from ``config.json``'s ``model`` and ``data`` sections, in eval mode with no weights loaded."""
    model = SynthesizerTrn(data_config["filter_length"] // 2 + 1, n_speakers=data_config.get("n_speakers", 0),
                           **model_config)
    return model.eval()
