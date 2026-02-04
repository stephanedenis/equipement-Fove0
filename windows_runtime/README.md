# FOVE Windows Runtime Files

This directory contains reference files from the original FOVE Windows runtime.

## Contents

### driver/
Windows USB driver files for the FOVE 0 headset:
- `FOVE0.inf` - Windows driver INF file
- `FOVE0.cat` - Driver catalog (signature)
- `x64/` - 64-bit driver binaries

### readme.txt
Original FOVE runtime readme.

### thirdparty.txt
Third-party licenses and attributions.

## Windows Executables (Not Included)

The following executables are NOT included in this repository due to size.
They can be obtained from the Wayback Machine archive of the FOVE website.

| File | Size | Description |
|------|------|-------------|
| FoveServiceHost.exe | 11.7 MB | Main FOVE service |
| FoveCompanion.exe | 5.6 MB | Companion app |
| FoveCompositorApplication.exe | 5.5 MB | VR compositor |
| FoveConfigurationTool.exe | 6.0 MB | Configuration tool |
| FoveTray.exe | 5.5 MB | System tray app |
| CalibrateGyros.exe | 1.4 MB | Gyroscope calibration |
| FirmwareUpdate.exe | 1.0 MB | Firmware update tool |
| MirrorClient.exe | 2.4 MB | Mirror display client |

### DLLs
| File | Size | Description |
|------|------|-------------|
| FoveClient.dll | 2.4 MB | Client library |
| EyeTracking.dll | 2.8 MB | Eye tracking library |
| PositionTracking.dll | 3.3 MB | Position tracking |
| D3DCompiler_47.dll | 4.2 MB | DirectX shader compiler |

## How to Obtain Runtime

1. Visit: https://web.archive.org/web/*/https://www.getfove.com/*
2. Look for the FOVE Runtime installer download
3. Extract the installer (it's a self-extracting archive)

## Running Under Wine (Linux)

The FOVE Windows runtime can run under Wine with limited functionality:

```bash
# Install Visual C++ runtime
winetricks vcrun2015

# Run service host
cd /path/to/fove_runtime/bin
wine ./FoveServiceHost.exe
```

**Note**: Wine successfully reads HID data from the headset, but the same
zero-data issue occurs as with native Linux access (hardware problem).

## USB Device IDs

| Device | VID:PID | Description |
|--------|---------|-------------|
| Hub (3-port) | 2d3c:6502 | Full power mode |
| Hub (1-port) | 2d3c:6500 | Low power mode |
| HMD | 2d3c:0000 | Main headset |
| Cameras | 2d3c:0002 | Eye tracking cameras |
