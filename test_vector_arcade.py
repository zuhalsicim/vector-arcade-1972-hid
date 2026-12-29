#!/usr/bin/env python3
"""Automated Hardware Demultiplexer, Physics & OpenCL P31 CRT Verification Suite for VectorArcade 1972."""

from __future__ import annotations

import math
from pathlib import Path
import tempfile
import unittest

import numpy as np

from vector_arcade_opencl import (
    DualMousePaddleDemuxer,
    Pong1972State,
    Spacewar1962State,
    VectorCRTRenderer,
    discover_usb_hid_arcade_devices,
    run_benchmark,
)


class TestVectorArcade1972(unittest.TestCase):
    def test_01_rawinput_dual_mouse_demultiplexer_isolation(self) -> None:
        devices = discover_usb_hid_arcade_devices()
        self.assertGreaterEqual(len(devices), 2)
        demux = DualMousePaddleDemuxer(p1_handle=0xAA01, p2_handle=0xBB02, sensitivity=0.002)

        # P1 motion must never contaminate P2 rotary paddle
        tag1 = demux.ingest_raw_mouse_packet(0xAA01, dx=120, dy=0, button_down=True)
        self.assertEqual(tag1, "P1")
        self.assertAlmostEqual(demux.p1_pos, 0.74, places=4)
        self.assertAlmostEqual(demux.p2_pos, 0.50, places=4)
        self.assertTrue(demux.p1_fire)
        self.assertFalse(demux.p2_fire)

        # P2 motion must never contaminate P1 rotary paddle
        tag2 = demux.ingest_raw_mouse_packet(0xBB02, dx=-150, dy=0, button_down=True)
        self.assertEqual(tag2, "P2")
        self.assertAlmostEqual(demux.p1_pos, 0.74, places=4)
        self.assertAlmostEqual(demux.p2_pos, 0.20, places=4)

    def test_02_pong1972_deflection_and_spacewar1962_orbital_stability(self) -> None:
        pong = Pong1972State(width=640.0, height=480.0, ball_x=42.0, ball_y=240.0, ball_vx=-300.0, ball_vy=20.0)
        pong.step(dt=0.03, p1_norm=0.50, p2_norm=0.50)
        self.assertGreater(pong.ball_vx, 0.0, "Left P1 paddle should reflect ball velocity rightward")
        self.assertEqual(pong.last_audio_hz, 490.0)

        sw = Spacewar1962State(width=640.0, height=480.0)
        cx, cy = 320.0, 240.0
        r0 = math.hypot(sw.ships[0].x - cx, sw.ships[0].y - cy)
        for _ in range(240):
            sw.step(1.0 / 120.0, 0.25, 0.75, thrust=False)
        r1 = math.hypot(sw.ships[0].x - cx, sw.ships[0].y - cy)
        self.assertLess(abs(r1 - r0) / r0, 0.06, "Symplectic central-star orbit should remain bounded")

    def test_03_opencl_p31_phosphor_persistence_and_bloom(self) -> None:
        crt = VectorCRTRenderer(width=320, height=240, prefer_opencl=True)
        segs = [(40.0, 120.0, 280.0, 120.0, 1.6)]
        frame1, _ = crt.render_vectors(segs, decay_factor=0.82, readback_rgba=True)
        peak_g1 = int(frame1[120, 160, 1])
        bg_g1 = int(frame1[10, 10, 1])
        self.assertGreater(peak_g1, 210, "Vector electron beam center must excite bright P31 green phosphor")
        self.assertLess(bg_g1, 30)

        # Render empty segment list: P31 phosphor afterglow must decay smoothly rather than drop to 0
        frame2, _ = crt.render_vectors([], decay_factor=0.80, readback_rgba=True)
        afterglow_g2 = int(frame2[120, 160, 1])
        self.assertGreater(afterglow_g2, 120)
        self.assertLess(afterglow_g2, peak_g1)

    def test_04_end_to_end_benchmark_json(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            rep = run_benchmark(Path(td))
            min_fps = 60.0 if rep.get("using_opencl") else 1.0
            self.assertGreater(rep["max_theoretical_fps"], min_fps)
            self.assertTrue((Path(td) / "vector_arcade_benchmark.json").exists())


if __name__ == "__main__":
    unittest.main()
