# FOVE 0 HID Protocol Documentation

Ce document décrit le protocole HID utilisé par le casque FOVE 0 Kickstarter,
basé sur l'analyse par reverse engineering.

---

## Vue d'Ensemble

Le FOVE 0 utilise un périphérique HID USB pour:
- Communication de contrôle (wake/sleep, configuration)
- Streaming des données IMU
- Potentiellement contrôle des caméras

### Identifiants USB

| Composant | VID | PID | Class |
|-----------|-----|-----|-------|
| Hub interne | 2d3c | 6502 | Hub |
| HMD Control | 2d3c | 0000 | HID |
| Eye Cameras | 2d3c | 0002 | Video |

---

## Feature Reports

### Report ID 0 - Status/Control

**GET_FEATURE (8 bytes)**
```
Offset 0: Status byte
  0xCC = Standby (device sleeping)
  0xAA = Active (device awake)
  Other = Unknown state
  
Offset 1-7: Reserved (zeros)
```

**SET_FEATURE - Wake Sequence**
```python
# Step 1: Prepare wake
SET_FEATURE(0, [0x01, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00])
time.sleep(0.1)

# Step 2: Activate
SET_FEATURE(0, [0xAA, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00])
time.sleep(0.3)

# Verify with GET_FEATURE - should return 0xAA
```

**SET_FEATURE - Sleep**
```python
SET_FEATURE(0, [0xCC, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00])
```

### Report ID 1 - Extended Control

Accepte des commandes mais fonction exacte inconnue.
Tous les SET_FEATURE retournent OK.

```python
SET_FEATURE(1, [cmd, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00])
# cmd tested: 0x00, 0x01, 0x02, 0x10, 0x80, 0xFF - all accepted
```

### Report IDs 2 et 3

Également acceptés par le firmware mais fonction inconnue.

---

## HID Report Descriptor

Le descriptor HID fait 77 bytes et définit la structure suivante :

```
Raw descriptor (hex):
0000: 05 03 09 06 A1 01 06 00 FF 09 01 A1 02 06 00 FF
0010: 09 55 15 00 26 FF 00 75 08 95 01 B1 82 05 01 09
0020: 3A 27 00 00 00 80 27 FF FF FF 7F 75 20 95 0B 81
0030: 02 09 3B 15 00 26 FF 00 75 08 95 0C 81 02 09 3B
0040: 15 00 26 FF 00 75 08 95 08 91 82 C0 C0
```

### Structure Parsée

```
Usage Page: 3 (Desktop)
Usage: 6 (Keyboard - repurposed)
Collection: Application
  Usage Page: 0xFF00 (Vendor Specific)
  Usage: 1
  Collection: Logical
    Usage Page: 0xFF00 (Vendor Specific)
    Usage: 0x55
    Logical Min: 0
    Logical Max: 255
    Report Size: 8 bits
    Report Count: 1
    Feature: Variable (1 byte - Status/Control)
    
    Usage Page: 1 (Generic Desktop)
    Usage: 0x3A (Rx - rotation)
    Logical Min: -2147483648
    Logical Max: 2147483647
    Report Size: 32 bits
    Report Count: 11
    Input: Variable (44 bytes - IMU int32 data)
    
    Usage: 0x3B (Ry)
    Logical Min: 0
    Logical Max: 255
    Report Size: 8 bits
    Report Count: 12
    Input: Variable (12 bytes - Status/flags)
    
    Usage: 0x3B (Ry)
    Logical Min: 0
    Logical Max: 255
    Report Size: 8 bits
    Report Count: 8
    Output: Variable (8 bytes - Commands)
  End Collection
End Collection
```

### Summary

| Type | Usage | Size | Description |
|------|-------|------|-------------|
| Feature | 0x55 | 1 byte | Control (wake/sleep status) |
| Input | 0x3A | 44 bytes | 11 × int32 IMU values |
| Input | 0x3B | 12 bytes | Status/flags |
| Output | 0x3B | 8 bytes | Commands |
| **Total Input** | | **56 bytes** | Matches observed data |

---

## Input Reports - IMU Data

### Format General

| Champ | Taille | Description |
|-------|--------|-------------|
| Total | 56 bytes | Report IMU complet |
| Rate | ~940 Hz | Fréquence d'envoi |

### Structure Supposée (casque fonctionnel)

```c
struct FoveIMUReport {
    // Gyroscope (rad/s, int16 scaled)
    int16_t gyro_x;      // Offset 0-1
    int16_t gyro_y;      // Offset 2-3
    int16_t gyro_z;      // Offset 4-5
    
    // Accéléromètre (m/s², int16 scaled)
    int16_t accel_x;     // Offset 6-7
    int16_t accel_y;     // Offset 8-9
    int16_t accel_z;     // Offset 10-11
    
    // Magnétomètre (optionnel)
    int16_t mag_x;       // Offset 12-13
    int16_t mag_y;       // Offset 14-15
    int16_t mag_z;       // Offset 16-17
    
    // Quaternion orientation (calculé par MCU)
    float quat_w;        // Offset 18-21
    float quat_x;        // Offset 22-25
    float quat_y;        // Offset 26-29
    float quat_z;        // Offset 30-33
    
    // Timestamp
    uint32_t timestamp;  // Offset 34-37
    
    // Reserved/Unknown
    uint8_t reserved[18]; // Offset 38-55
};
```

**Note**: Cette structure est hypothétique. Le casque testé envoyait des données nulles.

### Données Observées (casque défaillant)

```
Offset 00-44: 0x00 (tous zéros)
Offset 45:    0x80 (bit 7 set - flag erreur?)
Offset 46-47: 0xFF 0x03 → 0x03FF = 1023 (valeur max 10 bits)
Offset 48:    0x01 (compteur ou ID)
Offset 49-55: 0x00
```

### Interprétation des Erreurs

| Byte | Valeur | Signification Probable |
|------|--------|------------------------|
| 45 | 0x80 | Bit 7 = "données invalides" |
| 46-47 | 0x03FF | Code erreur ou saturation |
| 48 | 0x01 | Compteur de frames |

---

## Implémentation Linux

### IOCTL pour Feature Reports

```python
import fcntl

# SET_FEATURE
def HIDIOCSFEATURE(size):
    return 0xC0004806 | ((size + 1) << 16)

# GET_FEATURE  
def HIDIOCGFEATURE(size):
    return 0xC0004807 | ((size + 1) << 16)

# Utilisation
with open("/dev/hidraw3", "r+b", buffering=0) as f:
    # SET_FEATURE
    buf = bytes([report_id]) + data
    fcntl.ioctl(f.fileno(), HIDIOCSFEATURE(len(data)), buf)
    
    # GET_FEATURE
    buf = bytearray([report_id] + [0] * size)
    fcntl.ioctl(f.fileno(), HIDIOCGFEATURE(size), buf)
    result = bytes(buf[1:])  # Skip report ID
```

### Lecture Input Reports

```python
with open("/dev/hidraw3", "rb") as f:
    while True:
        data = f.read(56)  # Blocking read
        # Process IMU data
```

---

## Règles udev

Pour accès sans root:

```bash
# /etc/udev/rules.d/99-fove.rules

# FOVE USB Hub
SUBSYSTEM=="usb", ATTR{idVendor}=="2d3c", ATTR{idProduct}=="6502", MODE="0666"

# FOVE HMD (HID)
SUBSYSTEM=="usb", ATTR{idVendor}=="2d3c", ATTR{idProduct}=="0000", MODE="0666"
SUBSYSTEM=="hidraw", ATTRS{idVendor}=="2d3c", ATTRS{idProduct}=="0000", MODE="0666"

# FOVE Eye Cameras
SUBSYSTEM=="usb", ATTR{idVendor}=="2d3c", ATTR{idProduct}=="0002", MODE="0666"
SUBSYSTEM=="video4linux", ATTRS{idVendor}=="2d3c", MODE="0666"
```

Recharger:
```bash
sudo udevadm control --reload-rules
sudo udevadm trigger
```

---

## Comparaison avec Runtime Windows

Le runtime Windows (FoveServiceHost.exe) sous Wine reçoit les mêmes données
que Linux natif, confirmant que le problème est hardware et non driver.

### Trace Wine HID
```
00d8:trace:hid:deliver_next_report device input report length 56:
00000000  00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
00000010  00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
00000020  00 00 00 00 00 00 00 00 00 00 00 00 00 80 ff 03
00000030  01 00 00 00 00 00 00 00
```

---

## TODO - Validation avec Casque Fonctionnel

Une fois le hardware réparé, valider:

1. [ ] Structure exacte des données IMU
2. [ ] Facteurs de conversion (raw → SI units)
3. [ ] Format du timestamp
4. [ ] Signification des bytes 38-55
5. [ ] Protocole des caméras œil
6. [ ] Commandes de calibration

---

## Références

- USB HID Specification: https://www.usb.org/hid
- Linux hidraw: https://www.kernel.org/doc/html/latest/hid/hidraw.html
- FOVE Developer SDK (archives): Wayback Machine
