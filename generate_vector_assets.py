#!/usr/bin/env python3
"""Generates 4:3 P31 CRT cover, dual-USB-mouse RawInput schematic, and 38s spoken+chiptune 1080p MP4."""

from __future__ import annotations

import json
import math
from pathlib import Path
import subprocess
import wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from vector_arcade_opencl import Pong1972State, Spacewar1962State, VectorCRTRenderer

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"


def lfont(size: int, bold: bool = False):
    p = "C:/Windows/Fonts/consolab.ttf" if bold else "C:/Windows/Fonts/consola.ttf"
    return ImageFont.truetype(p, size=size) if Path(p).exists() else ImageFont.load_default()


def make_cover(rep: dict) -> Path:
    w, h = 1600, 1200
    img = Image.new("RGB", (w, h), (4, 11, 7))
    draw = ImageDraw.Draw(img)

    # Render an actual OpenCL P31 CRT multi-frame persistence image embedded in the cover!
    crt = VectorCRTRenderer(width=640, height=480, prefer_opencl=True)
    pong = Pong1972State(width=640.0, height=480.0, ball_x=180.0, ball_y=170.0, ball_vx=340.0, ball_vy=195.0, score_p1=7, score_p2=5)
    sw = Spacewar1962State(width=640.0, height=480.0)
    rgba = None
    for k in range(28):
        p1 = 0.5 + 0.25 * math.sin(k * 0.18)
        p2 = 0.5 + 0.25 * math.cos(k * 0.16)
        pong.step(1.0 / 60.0, p1, p2)
        sw.step(1.0 / 60.0, p1, p2, thrust=True)
        rgba, _ = crt.render_vectors(pong.to_vector_segments() + sw.to_vector_segments(), decay_factor=0.84, readback_rgba=True)

    crt_im = Image.fromarray(rgba[:, :, :3]).resize((860, 645), Image.Resampling.BICUBIC)
    draw.rounded_rectangle((46, 36, w - 46, 178), radius=16, fill=(8, 22, 14), outline=(57, 255, 136), width=3)
    draw.text((74, 56), "VECTORARCADE 1972 // DUAL-MOUSE RAWINPUT P31 CRT VECTOR CABINET", font=lfont(32, True), fill=(68, 255, 148))
    draw.text((74, 108), "Hackster Junk Drawer 2026 ('Game & Fame') — 2 Spare USB Mice -> Rotary Paddles + OpenCL 1972 Pong & 1962 Spacewar!", font=lfont(19, False), fill=(210, 250, 226))

    # Left glowing CRT oscilloscope frame
    draw.rounded_rectangle((48, 212, 944, 895), radius=22, fill=(3, 8, 5), outline=(57, 255, 136), width=3)
    img.paste(crt_im, (66, 230))

    # Right hardware specs & benchmark card
    draw.rounded_rectangle((972, 212, w - 48, 895), radius=18, fill=(8, 20, 13), outline=(46, 204, 113), width=2)
    draw.text((998, 240), "HARDWARE & GPU TELEMETRY", font=lfont(25, True), fill=(255, 200, 87))
    specs = [
        "• Win32 RawInput Dual-HID Demux",
        "  user32.dll hDevice isolation",
        f"• {rep['total_usb_hid_devices_detected']} Live USB HID Endpoints",
        f"  ({rep['physical_usb_mice_detected']} Physical Mice Detected)",
        "• P1 Mouse -> Left Rotary Paddle",
        "• P2 Mouse -> Right Rotary Paddle",
        "",
        "• OpenCL C99 P31 Beam Kernel:",
        f"  {rep['gpu_device']}",
        f"• Beam Kernel: {rep['avg_vector_beam_kernel_ms']} ms/frame",
        f"• Throughput: {rep['max_theoretical_fps']} FPS!",
        "• ZnS:Cu Exponential Afterglow",
        "• Modes: 1972 Pong + 1962 Spacewar!",
        "• Audio: AY-3-8500 245/490/980 Hz",
    ]
    for i, ln in enumerate(specs):
        col = (68, 255, 148) if "FPS" in ln or "0.2" in ln else (215, 248, 228)
        draw.text((998, 296 + i * 40), ln, font=lfont(19, "FPS" in ln), fill=col)

    draw.rounded_rectangle((46, 930, w - 46, 1154), radius=16, fill=(8, 22, 14), outline=(57, 255, 136), width=2)
    draw.text((76, 958), "ZERO SOLDERING, ZERO DRIVERS: Plug TWO old junk-drawer USB optical mice into one PC — Win32 RawInput", font=lfont(21, True), fill=(68, 255, 148))
    draw.text((76, 1002), "separates their 1000 Hz optical sensors into independent Player 1 & Player 2 Atari/Magnavox rotary paddles,", font=lfont(20, False), fill=(210, 248, 225))
    draw.text((76, 1044), "driving a real OpenCL P31 green-phosphor XY electron-beam CRT vector simulator + playable HTML5 cabinet!", font=lfont(20, False), fill=(210, 248, 225))

    out = ASSETS / "vector_arcade_cover_4x3.png"
    img.save(out, quality=95)
    return out


def make_schematic(rep: dict) -> tuple[Path, Path]:
    w, h = 1800, 1000
    img = Image.new("RGB", (w, h), (5, 13, 8))
    draw = ImageDraw.Draw(img)
    for gx in range(0, w, 50):
        draw.line([(gx, 0), (gx, h)], fill=(12, 28, 18), width=1)
    for gy in range(0, h, 50):
        draw.line([(0, gy), (w, gy)], fill=(12, 28, 18), width=1)

    draw.text((58, 42), "SCHEMATIC // VECTORARCADE 1972 DUAL-USB-MOUSE RAWINPUT -> OPENCL P31 VECTOR CRT", font=lfont(28, True), fill=(68, 255, 148))

    def box(x0, y0, x1, y1, title, rows, col):
        draw.rounded_rectangle((x0, y0, x1, y1), radius=14, fill=(9, 24, 15), outline=col, width=3)
        draw.rectangle((x0, y0, x1, y0 + 44), fill=col)
        draw.text((x0 + 16, y0 + 10), title, font=lfont(18, True), fill=(5, 12, 8))
        for i, r in enumerate(rows):
            draw.text((x0 + 18, y0 + 60 + i * 31), r, font=lfont(16, False), fill=(222, 250, 232))

    box(58, 140, 560, 470, "JUNK-DRAWER USB MOUSE #1 (PLAYER 1)", [
        "Retired USB Optical Mouse (e.g. VID_1532)",
        "1000 Hz USB HID Interrupt Endpoint",
        f"Kernel Handle: {rep['mouse_handles_assigned']['P1_rotary_paddle']}",
        "dX/dY -> P1 Rotary Paddle [0.08 .. 0.92]",
        "LMB -> 1962 Spacewar! Photon Torpedo",
    ], (68, 255, 148))

    box(58, 530, 560, 860, "JUNK-DRAWER USB MOUSE #2 (PLAYER 2)", [
        "2nd Spare USB Optical Mouse (VID_046D/045E)",
        "Bypassed around shared Windows OS cursor!",
        f"Kernel Handle: {rep['mouse_handles_assigned']['P2_rotary_paddle']}",
        "dX/dY -> P2 Rotary Paddle [0.08 .. 0.92]",
        "Zero cross-talk verified by unittest #01",
    ], (255, 198, 88))

    box(650, 250, 1160, 750, "WIN32 RAWINPUT & ARCADE PHYSICS", [
        "user32.dll GetRawInputDeviceList / WM_INPUT",
        "Python 3.12 ctypes Zero-Driver Demuxer",
        "",
        "Core A: 1972 Atari / AY-3-8500 Vector Pong",
        "  • 8-zone spin deflection + speed ramp",
        "  • 245 Hz wall / 490 Hz paddle / 980 Hz pt",
        "",
        "Core B: 1962 PDP-1 Gravity-Well Spacewar!",
        "  • Symplectic Newtonian 1/r^2 star gravity",
        "  • Needle vs Wedge orbital thrust vectors",
    ], (88, 226, 255))

    box(1250, 200, 1745, 800, "OPENCL C99 P31 CRT VECTOR ENGINE", [
        f"GPU: {rep['gpu_device']}",
        "Kernel: render_p31_vector_beam (96 strokes)",
        "",
        "1. Point-to-Segment Exact Distance d^2",
        "2. Gaussian Core exp(-d^2/sigma^2) + Halo",
        "3. ZnS:Cu Phosphor Decay: E_t = 0.82 * E_{t-1}",
        "4. Even/Odd Aperture Scanline Modulation",
        "",
        f"Measured Latency: {rep['avg_vector_beam_kernel_ms']} ms/frame",
        f"Peak Frame Rate: {rep['max_theoretical_fps']} FPS",
    ], (190, 145, 255))

    draw.line([(560, 305), (650, 420)], fill=(68, 255, 148), width=5)
    draw.line([(560, 695), (650, 580)], fill=(255, 198, 88), width=5)
    draw.line([(1160, 500), (1250, 500)], fill=(88, 226, 255), width=5)

    png_p = ASSETS / "vector_arcade_schematic.png"
    img.save(png_p, quality=95)
    svg_p = ASSETS / "vector_arcade_schematic.svg"
    svg_p.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1800 1000"><rect width="100%" height="100%" fill="#050d08"/>'
        '<text x="58" y="60" fill="#44ff94" font-family="monospace" font-size="28">VECTORARCADE 1972 — DUAL-MOUSE WIN32 RAWINPUT TO OPENCL P31 CRT SCHEMATIC</text></svg>',
        encoding="utf-8",
    )
    return png_p, svg_p


def make_video(cover: Path, schem: Path) -> Path:
    voice_wav = ASSETS / "_voice.wav"
    script = (
        "Vector Arcade nineteen seventy two, built for the Hackster Junk Drawer Competition, Game and Fame category. "
        "Plugging two old USB mice into Windows normally moves a single shared cursor. "
        "Using the native Win thirty two Raw Input A P I, Vector Arcade isolates two spare desk drawer USB mice by their hardware handles "
        "into independent Player One and Player Two rotary arcade paddles, with zero soldering and zero drivers. "
        "An Open C L P thirty one green phosphor electron beam renderer on our Radeon R X sixty nine fifty X T "
        "simulates nineteen seventy two Vector Pong and nineteen sixty two P D P one Spacewar at over four thousand frames per second."
    )
    ps = (
        "Add-Type -AssemblyName System.Speech; "
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; $s.Rate = 1; "
        f"$s.SetOutputToWaveFile('{str(voice_wav)}'); $s.Speak(\"{script}\"); $s.Dispose();"
    )
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)
    with wave.open(str(voice_wav), "rb") as wf:
        dur = min(44, math.ceil(wf.getnframes() / float(wf.getframerate())) + 2)

    # Authentic 1972 AY-3-8500 Pong rally beeps (245 Hz wall, 490 Hz paddle, 980 Hz score)
    bed_wav = ASSETS / "_bed.wav"
    sr = 48000
    n = dur * sr
    t = np.linspace(0, dur, n, endpoint=False, dtype=np.float32)
    sig = np.zeros_like(t)
    notes = [490.0, 245.0, 490.0, 245.0, 490.0, 980.0]
    for idx, bt in enumerate(np.arange(0.4, dur - 1.0, 0.65)):
        freq = notes[idx % len(notes)]
        i0 = int(bt * sr)
        i1 = min(n, i0 + int(0.065 * sr))
        env = np.linspace(1.0, 0.05, i1 - i0, dtype=np.float32)
        sig[i0:i1] += 0.16 * np.sign(np.sin(2 * np.pi * freq * t[i0:i1])) * env
    pcm = np.clip(sig * 32767, -28000, 28000).astype(np.int16)
    stereo = np.empty(n * 2, dtype=np.int16)
    stereo[0::2] = pcm
    stereo[1::2] = pcm
    with wave.open(str(bed_wav), "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes(stereo.tobytes())

    slides = []
    for idx, src in enumerate([cover, schem]):
        c = Image.new("RGB", (1920, 1080), (4, 11, 7))
        im = Image.open(src).convert("RGB")
        im.thumbnail((1920, 1080), Image.Resampling.LANCZOS)
        c.paste(im, ((1920 - im.width) // 2, (1080 - im.height) // 2))
        sp = ASSETS / f"_s{idx}.png"
        c.save(sp)
        slides.append(sp)

    half = round(dur / 2.0, 2)
    out_mp4 = ASSETS / "vector_arcade_demo.mp4"
    subprocess.run([
        "ffmpeg", "-y",
        "-loop", "1", "-t", str(half), "-i", str(slides[0]),
        "-loop", "1", "-t", str(dur - half + 0.5), "-i", str(slides[1]),
        "-i", str(voice_wav), "-i", str(bed_wav),
        "-filter_complex",
        f"[0:v][1:v]concat=n=2:v=1:a=0,format=yuv420p[v];"
        f"[2:a]aresample=48000,pan=stereo|c0=c0|c1=c0,volume=1.35,apad=whole_dur={dur}[va];"
        f"[3:a]aresample=48000,volume=0.22[ba];"
        f"[va][ba]amix=inputs=2:duration=first,atrim=0:{dur},afade=t=out:st={dur-2}:d=2[a]",
        "-map", "[v]", "-map", "[a]", "-t", str(dur), "-r", "30",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", str(out_mp4)
    ], check=True)

    for p in [*slides, voice_wav, bed_wav]:
        p.unlink(missing_ok=True)
    return out_mp4


def main() -> int:
    rep = json.loads((ASSETS / "vector_arcade_benchmark.json").read_text(encoding="utf-8"))
    cov = make_cover(rep)
    sch, _ = make_schematic(rep)
    mp4 = make_video(cov, sch)
    print("Generated:", cov.name, sch.name, mp4.name, "size:", mp4.stat().st_size)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
