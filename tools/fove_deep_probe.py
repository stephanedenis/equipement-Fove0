#!/usr/bin/env python3
"""
FOVE 0 Deep Diagnostic Probe

This script performs extensive testing of the FOVE 0 headset to diagnose
hardware issues. It tests various HID commands and analyzes the responses.

Usage:
    python3 fove_deep_probe.py [--device /dev/hidrawX]
"""

import argparse
import fcntl
import os
import struct
import sys
import time
from typing import Optional


def HIDIOCSFEATURE(size: int) -> int:
    return 0xC0004806 | ((size + 1) << 16)


def HIDIOCGFEATURE(size: int) -> int:
    return 0xC0004807 | ((size + 1) << 16)


def set_feature(fd: int, report_id: int, data: bytes) -> bool:
    """Send a SET_FEATURE report"""
    buf = bytes([report_id]) + data
    try:
        fcntl.ioctl(fd, HIDIOCSFEATURE(len(data)), buf)
        return True
    except OSError as e:
        print(f"  SET_FEATURE error: {e}")
        return False


def get_feature(fd: int, report_id: int, size: int = 8) -> Optional[bytes]:
    """Get a GET_FEATURE report"""
    buf = bytearray([report_id] + [0] * size)
    try:
        fcntl.ioctl(fd, HIDIOCGFEATURE(size), buf)
        return bytes(buf[1:])
    except OSError:
        return None


def probe_feature_reports(fd: int):
    """Probe all possible feature reports"""
    print("1. Probing Feature Reports (ID 0-15)...")
    print("-" * 50)
    
    for report_id in range(16):
        for size in [8, 16, 32, 64]:
            data = get_feature(fd, report_id, size)
            if data and any(b != 0 for b in data):
                print(f"   Report {report_id} ({size}B): {data.hex()}")
                break


def test_wake_sequence(fd: int):
    """Test the wake sequence"""
    print("\n2. Testing Wake Sequence...")
    print("-" * 50)
    
    # Read initial status
    status = get_feature(fd, 0, 8)
    if status:
        print(f"   Initial status: 0x{status[0]:02X}")
    
    # Standard wake
    print("   Sending wake commands...")
    set_feature(fd, 0, bytes([0x01, 0, 0, 0, 0, 0, 0, 0]))
    time.sleep(0.1)
    set_feature(fd, 0, bytes([0xAA, 0, 0, 0, 0, 0, 0, 0]))
    time.sleep(0.5)
    
    status = get_feature(fd, 0, 8)
    if status:
        state = "ACTIVE" if status[0] == 0xAA else "STANDBY" if status[0] == 0xCC else "UNKNOWN"
        print(f"   Final status: 0x{status[0]:02X} ({state})")


def test_extended_commands(fd: int):
    """Test various command bytes"""
    print("\n3. Testing Extended Commands...")
    print("-" * 50)
    
    commands = [
        (0x02, "Init sensors"),
        (0x03, "Start streaming"),
        (0x04, "Stop streaming"),
        (0x10, "Reset"),
        (0x80, "Unknown 0x80"),
        (0xFF, "Full reset"),
    ]
    
    for cmd, desc in commands:
        result = set_feature(fd, 0, bytes([cmd, 0, 0, 0, 0, 0, 0, 0]))
        print(f"   0x{cmd:02X} ({desc}): {'OK' if result else 'FAIL'}")
        time.sleep(0.1)
    
    # Re-activate
    set_feature(fd, 0, bytes([0xAA, 0, 0, 0, 0, 0, 0, 0]))


def test_report_id_1(fd: int):
    """Test Report ID 1"""
    print("\n4. Testing Report ID 1...")
    print("-" * 50)
    
    commands = [0x00, 0x01, 0x02, 0x10, 0x80, 0xFF]
    for cmd in commands:
        result = set_feature(fd, 1, bytes([cmd, 0, 0, 0, 0, 0, 0, 0]))
        print(f"   SET_FEATURE(1, 0x{cmd:02X}): {'OK' if result else 'FAIL'}")
        time.sleep(0.05)


def analyze_imu_data(f, count: int = 50):
    """Analyze IMU data patterns"""
    print(f"\n5. Analyzing {count} IMU Frames...")
    print("-" * 50)
    
    os.set_blocking(f.fileno(), True)
    
    nonzero_positions = {}
    all_zeros_count = 0
    
    for i in range(count):
        data = f.read(56)
        if data:
            has_data = False
            for j, b in enumerate(data):
                if b != 0:
                    has_data = True
                    if j not in nonzero_positions:
                        nonzero_positions[j] = set()
                    nonzero_positions[j].add(b)
            if not has_data:
                all_zeros_count += 1
        time.sleep(0.01)
    
    print(f"   Frames analyzed: {count}")
    print(f"   All-zero frames: {all_zeros_count}")
    print(f"   Non-zero byte positions: {sorted(nonzero_positions.keys())}")
    
    if nonzero_positions:
        print("\n   Non-zero byte analysis:")
        for pos in sorted(nonzero_positions.keys()):
            values = nonzero_positions[pos]
            if len(values) <= 5:
                print(f"     Byte {pos}: {[hex(v) for v in sorted(values)]}")
            else:
                print(f"     Byte {pos}: {len(values)} unique values (range 0x{min(values):02X}-0x{max(values):02X})")


def check_usb_info():
    """Check USB device information"""
    print("\n6. USB Device Information...")
    print("-" * 50)
    
    try:
        import subprocess
        result = subprocess.run(['lsusb', '-d', '2d3c:'], 
                              capture_output=True, text=True)
        if result.stdout:
            for line in result.stdout.strip().split('\n'):
                print(f"   {line}")
        else:
            print("   No FOVE devices found")
    except Exception as e:
        print(f"   Error running lsusb: {e}")


def generate_report(fd: int, f):
    """Generate a diagnostic report"""
    print("\n" + "=" * 60)
    print("FOVE 0 DIAGNOSTIC SUMMARY")
    print("=" * 60)
    
    # Status
    status = get_feature(fd, 0, 8)
    if status:
        state = "ACTIVE" if status[0] == 0xAA else "STANDBY" if status[0] == 0xCC else f"UNKNOWN (0x{status[0]:02X})"
        print(f"\nDevice Status: {state}")
    
    # Quick IMU check
    os.set_blocking(fd, True)
    data = f.read(56)
    if data:
        nonzero = [i for i, b in enumerate(data) if b != 0]
        if len(nonzero) == 0:
            print("IMU Data: ALL ZEROS (likely hardware fault)")
        elif len(nonzero) < 10:
            print(f"IMU Data: PARTIAL (only bytes {nonzero} have data)")
            print("          This suggests sensor communication failure")
        else:
            print("IMU Data: OK (data present)")
    
    print("\n" + "=" * 60)


def main():
    parser = argparse.ArgumentParser(description="FOVE 0 Deep Diagnostic Probe")
    parser.add_argument("--device", "-d", default="/dev/hidraw3",
                       help="HID device path")
    args = parser.parse_args()
    
    if not os.path.exists(args.device):
        print(f"Error: Device not found: {args.device}")
        sys.exit(1)
    
    print("=" * 60)
    print("FOVE 0 Deep Diagnostic Probe")
    print(f"Device: {args.device}")
    print("=" * 60)
    
    try:
        with open(args.device, "r+b", buffering=0) as f:
            fd = f.fileno()
            
            check_usb_info()
            probe_feature_reports(fd)
            test_wake_sequence(fd)
            test_extended_commands(fd)
            test_report_id_1(fd)
            analyze_imu_data(f)
            generate_report(fd, f)
            
    except PermissionError:
        print(f"Error: Permission denied for {args.device}")
        print("Run with sudo or configure udev rules")
        sys.exit(1)


if __name__ == "__main__":
    main()
