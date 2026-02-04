# Equipement Fove0

FOVE 0 Kickstarter headset support for Linux - drivers, tools, and documentation.

## ⚠️ Hardware Status

**Current State**: The tested FOVE 0 unit has an internal hardware issue.
See [docs/DIAGNOSTIC_REPORT.md](docs/DIAGNOSTIC_REPORT.md) for details.

The USB microcontroller works, but internal sensor communication is broken.
Hardware repair is required before software development can continue.

## Documentation

| Document | Description |
|----------|-------------|
| [DIAGNOSTIC_REPORT.md](docs/DIAGNOSTIC_REPORT.md) | Complete hardware diagnostic |
| [HID_PROTOCOL.md](docs/HID_PROTOCOL.md) | Reverse-engineered HID protocol |
| [ROADMAP.md](docs/ROADMAP.md) | Development plan for Linux support |

## Tools

Python tools for FOVE 0 communication and diagnostics:

```bash
# Wake up headset and show status
python3 tools/fove_hid_init.py --wake --status

# Monitor IMU data
python3 tools/fove_hid_init.py --monitor 100

# Run full diagnostic
python3 tools/fove_deep_probe.py
```

### Requirements
- Python 3.6+
- Linux with hidraw support
- Access to /dev/hidraw device (udev rules or root)

### udev Rules

For non-root access, create `/etc/udev/rules.d/99-fove.rules`:

```bash
SUBSYSTEM=="usb", ATTR{idVendor}=="2d3c", MODE="0666"
SUBSYSTEM=="hidraw", ATTRS{idVendor}=="2d3c", MODE="0666"
```

Then reload: `sudo udevadm control --reload-rules && sudo udevadm trigger`

## OpenXR Application (Future)

Once hardware is repaired, this project will include:

- OpenXR runtime for FOVE 0
- Eye tracking support
- Stereo rendering pipeline

### Build Requirements

- C++17 compatible compiler (GCC/Clang/MSVC)
- CMake 3.15+
- OpenGL 4.5+
- OpenXR SDK
- GLFW3
- GLM

### Building

```bash
cd equipement-Fove0
mkdir -p build
cd build
cmake -DCMAKE_BUILD_TYPE=Debug ..
cmake --build .
```

## Project Structure

```
├── docs/                # Documentation
│   ├── DIAGNOSTIC_REPORT.md
│   ├── HID_PROTOCOL.md
│   └── ROADMAP.md
├── tools/               # Python diagnostic tools
│   ├── fove_hid_init.py
│   └── fove_deep_probe.py
├── src/                 # C++ source files
│   ├── main.cpp
│   ├── renderer.cpp
│   └── xr_interface.cpp
├── include/             # Header files
│   ├── renderer.h
│   └── xr_interface.h
└── CMakeLists.txt      # CMake build configuration
```

## FOVE 0 Kickstarter Specifications

| Feature | Value |
|---------|-------|
| Display | 2560x1440 OLED |
| Refresh | 70 Hz |
| FOV | 100° |
| Eye Tracking | Infrared cameras |
| Tracking | IMU (6DOF orientation) |
| Connection | USB 3.0 + HDMI |

### USB Device IDs

| Device | VID:PID | Description |
|--------|---------|-------------|
| Hub | 2d3c:6502 | Internal 3-port hub |
| HMD | 2d3c:0000 | IMU/Control interface |
| Cameras | 2d3c:0002 | Eye tracking cameras |

## Contributing

This is a reverse-engineering effort. Contributions welcome:

1. If you have a working FOVE 0, please share IMU data captures
2. Protocol documentation improvements
3. Driver development
4. OpenXR runtime implementation

## References

- [OpenXR Documentation](https://www.khronos.org/openxr/)
- [OpenHMD](http://www.openhmd.net/) - Open source VR drivers
- [Monado](https://monado.dev/) - OpenXR runtime reference
- [Linux hidraw](https://www.kernel.org/doc/html/latest/hid/hidraw.html)

## License

TBD - Awaiting project license decision.
