from __future__ import annotations

import math
from typing import Any

import torch


def get_waveform(audio: dict[str, Any]) -> tuple[torch.Tensor, int]:
    if not isinstance(audio, dict):
        raise TypeError("Expected a ComfyUI AUDIO dictionary.")
    waveform = audio.get("waveform")
    sample_rate = audio.get("sample_rate")
    if not isinstance(waveform, torch.Tensor) or sample_rate is None:
        raise ValueError("AUDIO must contain waveform and sample_rate.")
    return waveform.detach().cpu().float(), int(sample_rate)


def as_mono_2d(waveform: torch.Tensor) -> torch.Tensor:
    audio = waveform
    if audio.ndim == 3:
        audio = audio[0]
    if audio.ndim == 2:
        if audio.shape[0] > 1:
            audio = audio.mean(dim=0, keepdim=True)
    elif audio.ndim == 1:
        audio = audio.unsqueeze(0)
    else:
        raise ValueError(f"Unsupported waveform shape: {tuple(waveform.shape)}")
    return audio.contiguous()


def make_audio(waveform_2d: torch.Tensor, sample_rate: int) -> dict[str, Any]:
    wav = waveform_2d.detach().cpu().float()
    if wav.ndim == 1:
        wav = wav.unsqueeze(0)
    return {"waveform": wav.unsqueeze(0).contiguous(), "sample_rate": int(sample_rate)}


def dbfs_rms(wav: torch.Tensor) -> float:
    rms = torch.sqrt(torch.mean(torch.square(wav)) + 1e-12).item()
    return 20.0 * math.log10(max(rms, 1e-12))


def normalize_rms(wav: torch.Tensor, target_dbfs: float, max_gain_db: float = 18.0) -> torch.Tensor:
    current = dbfs_rms(wav)
    gain_db = max(-30.0, min(float(target_dbfs) - current, float(max_gain_db)))
    out = wav * (10.0 ** (gain_db / 20.0))
    peak = out.abs().max().item() if out.numel() else 0.0
    if peak > 0.98:
        out = out * (0.98 / peak)
    return out


def trim_silence(wav: torch.Tensor, sample_rate: int, threshold_db: float = -48.0, keep_ms: float = 80.0) -> torch.Tensor:
    if wav.numel() == 0:
        return wav
    mono = wav.mean(dim=0)
    frame = max(1, int(sample_rate * 0.02))
    hop = max(1, int(sample_rate * 0.01))
    if mono.numel() < frame:
        return wav
    frames = mono.unfold(0, frame, hop)
    rms = torch.sqrt(torch.mean(frames * frames, dim=1) + 1e-12)
    threshold = 10.0 ** (threshold_db / 20.0)
    active = torch.nonzero(rms > threshold).flatten()
    if active.numel() == 0:
        return wav
    keep = int(sample_rate * keep_ms / 1000.0)
    start = max(0, int(active[0].item() * hop) - keep)
    end = min(wav.shape[-1], int(active[-1].item() * hop + frame) + keep)
    return wav[..., start:end].contiguous()


def highpass_first_order(wav: torch.Tensor, sample_rate: int, cutoff_hz: float) -> torch.Tensor:
    if cutoff_hz <= 0 or wav.shape[-1] < 2:
        return wav
    rc = 1.0 / (2.0 * math.pi * float(cutoff_hz))
    dt = 1.0 / float(sample_rate)
    alpha = rc / (rc + dt)
    out = torch.empty_like(wav)
    out[..., 0] = wav[..., 0]
    for i in range(1, wav.shape[-1]):
        out[..., i] = alpha * (out[..., i - 1] + wav[..., i] - wav[..., i - 1])
    return out


def clean_reference_dsp(audio: dict[str, Any], strength: float, trim: bool, normalize: bool, highpass_hz: float, target_dbfs: float) -> tuple[dict[str, Any], dict[str, Any], str]:
    waveform, sr = get_waveform(audio)
    mono = as_mono_2d(waveform)
    before_len = mono.shape[-1]
    before_db = dbfs_rms(mono)
    work = mono - mono.mean(dim=-1, keepdim=True)
    if trim:
        work = trim_silence(work, sr)
    filtered = highpass_first_order(work, sr, highpass_hz)
    wet = max(0.0, min(float(strength), 1.0))
    # Align in case trimming changed length before mixing.
    if filtered.shape[-1] != work.shape[-1]:
        mixed = filtered
    else:
        mixed = work * (1.0 - wet) + filtered * wet
    if normalize:
        mixed = normalize_rms(mixed, target_dbfs)
    peak = mixed.abs().max().item() if mixed.numel() else 0.0
    if peak > 0.995:
        mixed = mixed * (0.995 / peak)
    removed = torch.zeros_like(mixed)
    if mixed.shape[-1] == work.shape[-1]:
        removed = (work - mixed).contiguous()
    report = (
        "Zonos2 TTS reference cleanup\n"
        f"Duration: {before_len / sr:.2f}s -> {mixed.shape[-1] / sr:.2f}s\n"
        f"RMS: {before_db:.1f} dBFS -> {dbfs_rms(mixed):.1f} dBFS\n"
        f"Strength: {wet:.2f}\n"
        f"High-pass: {float(highpass_hz):.1f} Hz\n"
        f"Target RMS: {float(target_dbfs):.1f} dBFS"
    )
    return make_audio(mixed, sr), make_audio(removed, sr), report
