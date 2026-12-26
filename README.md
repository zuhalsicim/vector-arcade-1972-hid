# VectorArcade 1972 — Dual Junk-Drawer USB Mice via Win32 RawInput to OpenCL P31-Phosphor CRT Vector Pong & 1962 Spacewar!

Built in December 2026 for the **Hackster.io Junk Drawer Competition** (**Game & Fame** category).

- **44s Spoken & Retro Chiptune Demo Video (YouTube):** https://youtu.be/QIWJdTHkiK4
- **GitHub Repository (MIT):** https://github.com/zuhalsicim/vector-arcade-1972-hid

Normally, plugging two spare USB mice into a PC just fights over a single shared Windows cursor. **VectorArcade 1972** uses the native **Win32 Raw Input API (`user32.dll` `GetRawInputDeviceList` / `GetRawInputDeviceInfoW` / `WM_INPUT`)** to isolate each physical USB mouse by its kernel `hDevice` handle—turning **two retired desk-drawer USB optical mice** into independent **1,000 Hz Player 1 & Player 2 rotary arcade paddles** with zero soldering and zero custom drivers!

On the display side, instead of flat raster rectangles, **VectorArcade 1972** runs a real **OpenCL C99 XY Electron-Beam & P31 `ZnS:Cu` Green-Phosphor Persistence Kernel (`render_p31_vector_beam`)** on an **AMD Radeon RX 6950 XT (`gfx1030`)** in **`0.2446 ms/frame` (`4,088.5 FPS`)** (with automatic vectorized NumPy fallback for any laptop/Raspberry Pi), rendering both **1972 Rotary-Paddle Vector Pong** (with authentic `245 Hz` / `490 Hz` / `980 Hz` AY-3-8500 square-wave telemetry) and **1962 PDP-1 Central-Star Gravity Spacewar!** (`Needle` vs `Wedge`).

![VectorArcade 1972 Cover](./assets/vector_arcade_cover_4x3.png)

![VectorArcade 1972 Hardware & OpenCL CRT Beam Schematic](./assets/vector_arcade_schematic.png)

## Quick Start

```bash
pip install numpy pillow pyopencl
python test_vector_arcade.py -v
python vector_arcade_opencl.py
start web/index.html
```

## License

MIT — see [`LICENSE`](./LICENSE).
