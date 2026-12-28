"""Opt-in render operation pack for the v0.2.9 Audio, Music, Scoring, FX, Visual & Soundscape engines.

Stdlib-only and cloud-free: defines ``V029_AUDIO_PACK`` using ``render.ops`` constructors without
modifying ``ops.CORE``. Pass ``(ops.CORE, V029_AUDIO_PACK)`` to ``ops.build_table`` to expose the
twelve pure-DSP CPU operations alongside the core table.
"""
from __future__ import annotations

import os
from typing import Any, Mapping

from ..ops import FILES, NO_MODEL, READS, SEATS_LIGHT, Pack, cpu_row, estimate
from ..protocol import Param
from .call_inputs import input_names, one_input, refuse, refuse_overwrite, tool

_HERE = os.path.dirname(os.path.abspath(__file__))
ELECTRONIC_MUSIC = os.path.join(_HERE, "electronic_music.py")
DJ_ENGINE = os.path.join(_HERE, "dj_engine.py")
SOUND_MIXING = os.path.join(_HERE, "sound_mixing.py")
SCORE_ORCHESTRATION = os.path.join(_HERE, "score_orchestration.py")
AUDIO_RESAMPLE_FX = os.path.join(_HERE, "audio_resample_fx.py")
AUDIO_VISUAL_REACTIVE = os.path.join(_HERE, "audio_visual_reactive.py")
AUDIO_STORY_ENV = os.path.join(_HERE, "audio_story_env.py")

_MUSIC_MODES = ("synth", "drums", "arrange")
_DJ_MIX_MODES = ("beatmatch", "transition", "mix")
_MIX_CONSOLE_MODES = ("eq", "sidechain", "master", "mix_stems")
_SCORE_MODES = ("compose", "symphony", "midi_fx")
_RESAMPLE_FX_MODES = ("resample", "fx_chain")
_MUSIC_OUTPUTS = ("out/output.wav", "out/report.json")
_DJ_ANALYZE_OUTPUTS = ("out/grid.json", "out/report.json")
_MIX_CONSOLE_OUTPUTS = ("out/output.wav", "out/audit.json", "out/report.json")
_MIX_AUDIT_OUTPUTS = ("out/audit.json", "out/report.json")
_SCORE_COMPOSE_OUTPUTS = ("out/score.mid", "out/score.musicxml", "out/preview.wav", "out/report.json")
_SCORE_SYMPHONY_OUTPUTS = ("out/symphony.mid", "out/symphony.musicxml", "out/preview.wav", "out/report.json")
_SCORE_MIDI_FX_OUTPUTS = ("out/processed.mid", "out/report.json")
_RESAMPLE_FX_OUTPUTS = ("out/output.wav", "out/report.json")
_REACTIVE_CURVES_OUTPUTS = ("out/curves.json", "out/report.json")
_VISUALIZE_OUTPUTS = ("out/visual.png", "out/visual.svg", "out/report.json")
_MEME_FX_OUTPUTS = ("out/output.wav", "out/report.json")
_STORY_MIX_OUTPUTS = ("out/output.wav", "out/compliance.json", "out/report.json")
_SOUNDSCAPE_OUTPUTS = ("out/output.wav", "out/report.json")


def _require_suffix(call: Any, key: str, suffixes: tuple[str, ...]) -> str:
    value = one_input(call, key)
    if not value.lower().endswith(suffixes):
        raise refuse(f"params.{key} is a {' or '.join(suffixes)} file")
    return value


def _optional_wav(call: Any, key: str) -> None:
    if key in call.params:
        value = one_input(call, key)
        if not value.lower().endswith(".wav"):
            raise refuse(f"params.{key} is a .wav file")


def _check_spec_present(call: Any) -> str:
    spec_path = _require_suffix(call, "spec", (".json",))
    if spec_path not in input_names(call):
        raise refuse("params.spec is one of the call's inputs")
    return spec_path


def _music_synth_command(call: Any) -> list[str]:
    spec_path = _check_spec_present(call)
    mode = str(call.params.get("mode", "synth"))
    if mode not in _MUSIC_MODES:
        raise refuse(f"params.mode is one of {', '.join(_MUSIC_MODES)}")
    refuse_overwrite(call, *_MUSIC_OUTPUTS)
    return [tool(call, "python.gfx"), "-I", ELECTRONIC_MUSIC, mode, spec_path, "out"]


def _dj_analyze_command(call: Any) -> list[str]:
    spec_path = _check_spec_present(call)
    _optional_wav(call, "audio")
    refuse_overwrite(call, *_DJ_ANALYZE_OUTPUTS)
    return [tool(call, "python.gfx"), "-I", DJ_ENGINE, "analyze", spec_path, "out"]


def _dj_mix_outputs(params: Mapping[str, Any]) -> tuple[str, ...]:
    if params.get("mode") == "beatmatch":
        return ("out/output.wav", "out/grid.json", "out/report.json")
    return ("out/output.wav", "out/cue_sheet.json", "out/report.json")


def _dj_mix_command(call: Any) -> list[str]:
    spec_path = _check_spec_present(call)
    mode = str(call.params.get("mode", "mix"))
    if mode not in _DJ_MIX_MODES:
        raise refuse(f"params.mode is one of {', '.join(_DJ_MIX_MODES)}")
    refuse_overwrite(call, *_dj_mix_outputs(call.params))
    return [tool(call, "python.gfx"), "-I", DJ_ENGINE, mode, spec_path, "out"]


def _mix_console_command(call: Any) -> list[str]:
    spec_path = _check_spec_present(call)
    mode = str(call.params.get("mode", "mix_stems"))
    if mode not in _MIX_CONSOLE_MODES:
        raise refuse(f"params.mode is one of {', '.join(_MIX_CONSOLE_MODES)}")
    refuse_overwrite(call, *_MIX_CONSOLE_OUTPUTS)
    return [tool(call, "python.gfx"), "-I", SOUND_MIXING, mode, spec_path, "out"]


def _mix_audit_command(call: Any) -> list[str]:
    spec_path = _check_spec_present(call)
    _optional_wav(call, "audio")
    refuse_overwrite(call, *_MIX_AUDIT_OUTPUTS)
    return [tool(call, "python.gfx"), "-I", SOUND_MIXING, "audit", spec_path, "out"]


def _music_score_outputs(params: Mapping[str, Any]) -> tuple[str, ...]:
    mode = str(params.get("mode", "compose"))
    if mode == "symphony":
        return _SCORE_SYMPHONY_OUTPUTS
    if mode == "midi_fx":
        return _SCORE_MIDI_FX_OUTPUTS
    return _SCORE_COMPOSE_OUTPUTS


def _music_score_command(call: Any) -> list[str]:
    spec_path = _check_spec_present(call)
    mode = str(call.params.get("mode", "compose"))
    if mode not in _SCORE_MODES:
        raise refuse(f"params.mode is one of {', '.join(_SCORE_MODES)}")
    refuse_overwrite(call, *_music_score_outputs(call.params))
    return [tool(call, "python.gfx"), "-I", SCORE_ORCHESTRATION, mode, spec_path, "out"]


def _audio_resample_fx_command(call: Any) -> list[str]:
    spec_path = _check_spec_present(call)
    _optional_wav(call, "audio")
    mode = str(call.params.get("mode", "fx_chain"))
    if mode not in _RESAMPLE_FX_MODES:
        raise refuse(f"params.mode is one of {', '.join(_RESAMPLE_FX_MODES)}")
    refuse_overwrite(call, *_RESAMPLE_FX_OUTPUTS)
    return [tool(call, "python.gfx"), "-I", AUDIO_RESAMPLE_FX, mode, spec_path, "out"]


def _audio_reactive_curves_command(call: Any) -> list[str]:
    spec_path = _check_spec_present(call)
    _optional_wav(call, "audio")
    refuse_overwrite(call, *_REACTIVE_CURVES_OUTPUTS)
    return [tool(call, "python.gfx"), "-I", AUDIO_VISUAL_REACTIVE, "reactive_curves", spec_path, "out"]


def _audio_visualize_command(call: Any) -> list[str]:
    spec_path = _check_spec_present(call)
    _optional_wav(call, "audio")
    refuse_overwrite(call, *_VISUALIZE_OUTPUTS)
    return [tool(call, "python.gfx"), "-I", AUDIO_VISUAL_REACTIVE, "visualize", spec_path, "out"]


def _audio_meme_fx_command(call: Any) -> list[str]:
    spec_path = _check_spec_present(call)
    _optional_wav(call, "audio")
    refuse_overwrite(call, *_MEME_FX_OUTPUTS)
    return [tool(call, "python.gfx"), "-I", AUDIO_STORY_ENV, "meme_fx", spec_path, "out"]


def _audio_story_mix_command(call: Any) -> list[str]:
    spec_path = _check_spec_present(call)
    _optional_wav(call, "audio")
    refuse_overwrite(call, *_STORY_MIX_OUTPUTS)
    return [tool(call, "python.gfx"), "-I", AUDIO_STORY_ENV, "story_mix", spec_path, "out"]


def _audio_soundscape_command(call: Any) -> list[str]:
    spec_path = _check_spec_present(call)
    refuse_overwrite(call, *_SOUNDSCAPE_OUTPUTS)
    return [tool(call, "python.gfx"), "-I", AUDIO_STORY_ENV, "soundscape", spec_path, "out"]


V029_AUDIO_PACK = Pack(
    "v029_audio",
    (
        cpu_row(
            "music.synth",
            model_output=NO_MODEL,
            state=FILES,
            cacheable=True,
            seats=SEATS_LIGHT,
            wall=600,
            default_wall=120,
            max_files=2,
            declared=_MUSIC_OUTPUTS,
            command=_music_synth_command,
            params={
                "spec": Param("input", required=True),
                "mode": Param("enum", choices=_MUSIC_MODES),
            },
            est=estimate(3.0, "call", "design estimate, not yet measured: pure-DSP NumPy/SciPy synthesis at 48 kHz on CPU"),
            guidance=(
                "Synthesizes deterministic stereo WAV audio with the pure-DSP electronic music engine "
                "(PolyBLEP oscillators, 7-voice supersaw, 2/4-op FM, Karplus-Strong pluck, TB-303 bassline, "
                "808/909 drums, Euclidean patterns, risers, downlifters, and multi-track arrangements). "
                "mode selects synth (default), drums, or arrange; spec is a JSON file describing the voice, "
                "pattern, or tracks (with optional sr, bit_depth, and output_wav kept as output.wav). "
                "Writes out/output.wav and out/report.json."
            ),
        ),
        cpu_row(
            "dj.analyze",
            model_output=NO_MODEL,
            state=READS,
            cacheable=True,
            seats=SEATS_LIGHT,
            wall=300,
            default_wall=120,
            max_files=2,
            declared=_DJ_ANALYZE_OUTPUTS,
            command=_dj_analyze_command,
            params={
                "spec": Param("input", required=True),
                "audio": Param("input"),
            },
            est=estimate(2.0, "call", "design estimate, not yet measured: STFT onset/chroma beat grid and key analysis on CPU"),
            guidance=(
                "Analyzes WAV tracks for BPM, beat grid timestamps, downbeat phase, phrase energy, "
                "musical key, Camelot Wheel code, and optional harmonic setlist ordering. "
                "spec is a JSON file naming audio (a WAV input path) or tracks, plus optional min_bpm, "
                "max_bpm, beats_per_bar, phrase_bars, detect_key, and crate. optional params.audio declares "
                "a primary .wav input. Writes out/grid.json and out/report.json."
            ),
        ),
        cpu_row(
            "dj.mix",
            model_output=NO_MODEL,
            state=FILES,
            cacheable=True,
            seats=SEATS_LIGHT,
            wall=900,
            default_wall=120,
            max_files=3,
            declared=("out/output.wav", "out/cue_sheet.json", "out/report.json"),
            declares=_dj_mix_outputs,
            command=_dj_mix_command,
            params={
                "spec": Param("input", required=True),
                "mode": Param("enum", choices=_DJ_MIX_MODES),
            },
            est=estimate(5.0, "call", "design estimate, not yet measured: phase-vocoder beatmatching and DJ transitions on CPU"),
            guidance=(
                "Renders beatmatched decks, bar-aligned DJ transitions, or multi-track DJ mixes using "
                "pure NumPy/SciPy STFT phase-vocoder time-stretching and a 4th-order Linkwitz-Riley 3-band isolator. "
                "mode selects beatmatch, transition, or mix (default). spec is a JSON file naming the input WAV "
                "decks or tracks, transition styles (equal_power, bass_swap, filter_sweep, echo_out, fast_cut, "
                "backspin, stem_mashup), and optional key_lock, semitone, bit_depth, and output_wav (kept as output.wav). "
                "beatmatch writes out/output.wav, out/grid.json, and out/report.json; transition and mix write "
                "out/output.wav, out/cue_sheet.json, and out/report.json."
            ),
        ),
        cpu_row(
            "mix.console",
            model_output=NO_MODEL,
            state=FILES,
            cacheable=True,
            seats=SEATS_LIGHT,
            wall=900,
            default_wall=120,
            max_files=3,
            declared=_MIX_CONSOLE_OUTPUTS,
            command=_mix_console_command,
            params={
                "spec": Param("input", required=True),
                "mode": Param("enum", choices=_MIX_CONSOLE_MODES),
            },
            est=estimate(4.0, "call", "design estimate, not yet measured: multi-stem EQ, dynamics, sidechain, and mastering on CPU"),
            guidance=(
                "Processes and masters WAV audio through the pure-DSP mixing console (RBJ parametric EQ, "
                "Mid/Side width and sub-bass mono maker, bus compressor, external-key sidechain ducker, "
                "3-band Linkwitz-Riley multiband compressor, 4x oversampled true-peak limiter, algorithmic reverb, "
                "and tempo-synced delay). mode selects eq, sidechain, master, or mix_stems (default). "
                "spec is a JSON file naming the input WAV path(s) and chain settings (with output_wav kept as output.wav). "
                "Writes out/output.wav, out/audit.json, and out/report.json."
            ),
        ),
        cpu_row(
            "mix.audit",
            model_output=NO_MODEL,
            state=READS,
            cacheable=True,
            seats=SEATS_LIGHT,
            wall=300,
            default_wall=120,
            max_files=2,
            declared=_MIX_AUDIT_OUTPUTS,
            command=_mix_audit_command,
            params={
                "spec": Param("input", required=True),
                "audio": Param("input"),
            },
            est=estimate(2.0, "call", "design estimate, not yet measured: BS.1770-4 loudness, phase, sub-leak, and masking audit on CPU"),
            guidance=(
                "Audits a WAV mix or master for ITU-R BS.1770-4 / EBU R128 loudness, LRA, true peak, "
                "L/R phase correlation, mono-sum loss, sub-bass stereo leak, crest factor, 6-band spectral "
                "balance, and optional inter-stem 1/3-octave masking clashes. spec is a JSON file naming "
                "audio (and optional stems and sub_cutoff_hz); optional params.audio declares the primary .wav "
                "input. Writes out/audit.json and out/report.json."
            ),
        ),
        cpu_row(
            "music.score",
            model_output=NO_MODEL,
            state=FILES,
            cacheable=True,
            seats=SEATS_LIGHT,
            wall=600,
            default_wall=120,
            max_files=4,
            declared=_SCORE_COMPOSE_OUTPUTS,
            declares=_music_score_outputs,
            command=_music_score_command,
            params={
                "spec": Param("input", required=True),
                "mode": Param("enum", choices=_SCORE_MODES),
            },
            est=estimate(4.0, "call", "design estimate, not yet measured: symbolic scoring, orchestration, and MIDI FX on CPU"),
            guidance=(
                "Composes symbolic scores, symphonic mockups, and expressive MIDI transforms with the pure-DSP "
                "scoring engine (Roman-numeral/modal/Neo-Riemannian progressions, SATB voice-leading solver and audit, "
                "orchestral layout and transposing-instrument conversion, film hit-point tempo mapping, Decca Tree "
                "preview synthesis, MPE channel allocation, groove humanizer, and Scala .scl tuning). "
                "mode selects compose (default), symphony, or midi_fx; keep output filenames at their defaults. "
                "compose writes out/score.mid, out/score.musicxml, out/preview.wav, and out/report.json; "
                "symphony writes out/symphony.mid, out/symphony.musicxml, out/preview.wav, and out/report.json; "
                "midi_fx writes out/processed.mid and out/report.json."
            ),
        ),
        cpu_row(
            "audio.resample_fx",
            model_output=NO_MODEL,
            state=FILES,
            cacheable=True,
            seats=SEATS_LIGHT,
            wall=900,
            default_wall=120,
            max_files=2,
            declared=_RESAMPLE_FX_OUTPUTS,
            command=_audio_resample_fx_command,
            params={
                "spec": Param("input", required=True),
                "mode": Param("enum", choices=_RESAMPLE_FX_MODES),
                "audio": Param("input"),
            },
            est=estimate(4.0, "call", "design estimate, not yet measured: pure-DSP resampling, SFZ building, and FX chain on CPU"),
            guidance=(
                "Applies pure NumPy/SciPy resampling, granular clouds, vintage sampler/tape emulations, optional "
                "SFZ v2 instrument building, and creative FX chains (partitioned convolution and Hadamard FDN "
                "shimmer reverb, BBD chorus/flanger/phaser, channel vocoder, ADAA wavefolder, bitcrusher, ping-pong "
                "and reverse delay, and Haas/ITD panner). mode selects fx_chain (default) or resample; keep "
                "output_wav as output.wav. optional params.audio declares a primary .wav input. "
                "Writes out/output.wav and out/report.json (resample also writes out/instrument.sfz and out/samples/ "
                "when SFZ output is requested)."
            ),
        ),
        cpu_row(
            "audio.reactive_curves",
            model_output=NO_MODEL,
            state=READS,
            cacheable=True,
            seats=SEATS_LIGHT,
            wall=300,
            default_wall=120,
            max_files=2,
            declared=_REACTIVE_CURVES_OUTPUTS,
            command=_audio_reactive_curves_command,
            params={
                "spec": Param("input", required=True),
                "audio": Param("input"),
            },
            est=estimate(2.0, "call", "design estimate, not yet measured: frame-locked STFT/HPSS reactive curves on CPU"),
            guidance=(
                "Extracts frame-locked 6-band envelope curves, Schmitt-trigger kick/onset impulses, BPM/beat/bar "
                "tracking, STFT HPSS harmonic/percussive split, spectral descriptors, stereo width/correlation, "
                "Harding-style PSE flash-risk advisory, and Blender/GLSL/Manim/DMX/OSC cue exports. "
                "spec is a JSON file naming audio (keep output_curves as curves.json); optional params.audio "
                "declares a primary .wav input. Writes out/curves.json and out/report.json."
            ),
        ),
        cpu_row(
            "audio.visualize",
            model_output=NO_MODEL,
            state=FILES,
            cacheable=True,
            seats=SEATS_LIGHT,
            wall=600,
            default_wall=120,
            max_files=3,
            declared=_VISUALIZE_OUTPUTS,
            command=_audio_visualize_command,
            params={
                "spec": Param("input", required=True),
                "audio": Param("input"),
            },
            est=estimate(3.0, "call", "design estimate, not yet measured: headless stdlib PNG/SVG audio visualizer on CPU"),
            guidance=(
                "Renders deterministic headless PNG and SVG audio visualizations (waveform, spectrum_bars, "
                "radial_spectrum, goniometer, oscilloscope, spectrogram, cymatics, or multi-panel contact_sheet) "
                "with zero image-library dependencies. spec is a JSON file naming audio and optional style, width, "
                "height, fps, time_s, and frame_index (keep output_png as visual.png and output_svg as visual.svg); "
                "optional params.audio declares a primary .wav input. "
                "Writes out/visual.png, out/visual.svg, and out/report.json."
            ),
        ),
        cpu_row(
            "audio.meme_fx",
            model_output=NO_MODEL,
            state=FILES,
            cacheable=True,
            seats=SEATS_LIGHT,
            wall=600,
            default_wall=120,
            max_files=2,
            declared=_MEME_FX_OUTPUTS,
            command=_audio_meme_fx_command,
            params={
                "spec": Param("input", required=True),
                "audio": Param("input"),
            },
            est=estimate(3.0, "call", "design estimate, not yet measured: oversampled meme FX and procedural stingers on CPU"),
            guidance=(
                "Applies ear-safe pure-DSP meme FX and procedural stingers (deep_fry, bass_boost with 4x oversampled "
                "soft clip and <= -1.0 dBTP cap, nightcore, slowed_reverb, chipmunk/demon/robot character voices, "
                "stutter/ytp cuts, and vine_boom/record_scratch/dramatic_braam/metal_pipe/airhorn stingers). "
                "spec is a JSON file naming optional audio (or stinger/preset) and keeping output_wav as output.wav; "
                "optional params.audio declares a primary .wav input. Writes out/output.wav and out/report.json."
            ),
        ),
        cpu_row(
            "audio.story_mix",
            model_output=NO_MODEL,
            state=FILES,
            cacheable=True,
            seats=SEATS_LIGHT,
            wall=900,
            default_wall=120,
            max_files=3,
            declared=_STORY_MIX_OUTPUTS,
            command=_audio_story_mix_command,
            params={
                "spec": Param("input", required=True),
                "audio": Param("input"),
            },
            est=estimate(4.0, "call", "design estimate, not yet measured: radio drama/podcast assembly and compliance audit on CPU"),
            guidance=(
                "Assembles multi-character radio drama, audiobook, or podcast scenes with timed overlapping dialogue "
                "turns, L/C/R stage pan, distance air-absorption filtering, voice-over music-bed sidechain ducking, "
                "7 diegetic space filters, chapter stingers, and ACX/podcast/EBU R128 compliance audit. "
                "spec is a JSON file naming turns, target, optional chapters/sfx/music_bed, and keeping output_wav "
                "as output.wav; optional params.audio declares a primary .wav input. "
                "Writes out/output.wav, out/compliance.json, and out/report.json."
            ),
        ),
        cpu_row(
            "audio.soundscape",
            model_output=NO_MODEL,
            state=FILES,
            cacheable=True,
            seats=SEATS_LIGHT,
            wall=900,
            default_wall=120,
            max_files=2,
            declared=_SOUNDSCAPE_OUTPUTS,
            command=_audio_soundscape_command,
            params={
                "spec": Param("input", required=True),
            },
            est=estimate(4.0, "call", "design estimate, not yet measured: generative 16-emitter environmental soundscape on CPU"),
            guidance=(
                "Synthesizes stereo environmental and acoustic-ecology soundscapes from 16 procedural emitters "
                "across geophony, biophony, and anthrophony with ITD/ILD binaural panning, distance filtering, "
                "Doppler pass-by trajectories, circadian/weather automation, seamless equal-power loop wrap, "
                "and NDSI/comfort reporting. spec is a JSON file naming layers, duration_s, sr, circadian, weather, "
                "and keeping output_wav as output.wav. Writes out/output.wav and out/report.json."
            ),
        ),
    ),
)

__all__ = [
    "AUDIO_RESAMPLE_FX",
    "AUDIO_STORY_ENV",
    "AUDIO_VISUAL_REACTIVE",
    "DJ_ENGINE",
    "ELECTRONIC_MUSIC",
    "SCORE_ORCHESTRATION",
    "SOUND_MIXING",
    "V029_AUDIO_PACK",
]
