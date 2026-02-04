#!/usr/bin/env python3
"""
FOVE 0 HID Initialization and Wake Tool

This script provides low-level HID communication with the FOVE 0 headset.
It can wake the device, read status, and monitor IMU data.

Requirements:
- Linux with hidraw support
- Access to /dev/hidraw device (udev rules or root)
- Python 3.6+

Usage:
    python3 fove_hid_init.py [--device /dev/hidrawX] [--monitor]
"""

import argparse
import fcntl
import os
import struct
import sys
import time
from typing import Optional, Tuple


# IOCTL constants for HID feature reports
def HIDIOCSFEATURE(size: int) -> int:
    """Generate IOCTL code for SET_FEATURE"""
    return 0xC0004806 | ((size + 1) << 16)


def HIDIOCGFEATURE(size: int) -> int:
    """Generate IOCTL code for GET_FEATURE"""
    return 0xC0004807 | ((size + 1) << 16)


class FoveHID:
    """Low-level HID communication with FOVE 0 headset"""
    
    # Status values
    STATUS_STANDBY = 0xCC
    STATUS_ACTIVE = 0xAA
    
    def __init__(self, device_path: str = "/dev/hidraw3"):
        self.device_path = device_path
        self.fd: Optional[int] = None
        self.file = None
        
    def __enter__(self):
        self.open()
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        
    def open(self):
        """Open the HID device"""
        if not os.path.exists(self.device_path):
            raise FileNotFoundError(f"Device not found: {self.device_path}")
        self.file = open(self.device_path, "r+b", buffering=0)
        self.fd = self.file.fileno()
        
    def close(self):
        """Close the HID device"""
        if self.file:
            self.file.close()
            self.file = None
            self.fd = None
            
    def set_feature(self, report_id: int, data: bytes) -> bool:
        """Send a SET_FEATURE report"""
        if self.fd is None:
            raise RuntimeError("Device not open")
        buf = bytes([report_id]) + data
        try:
            fcntl.ioctl(self.fd, HIDIOCSFEATURE(len(data)), buf)
            return True
        except OSError as e:
            print(f"SET_FEATURE error: {e}")
            return False
            
    def get_feature(self, report_id: int, size: int = 8) -> Optional[bytes]:
        """Get a GET_FEATURE report"""
        if self.fd is None:
            raise RuntimeError("Device not open")
        buf = bytearray([report_id] + [0] * size)
        try:
            fcntl.ioctl(self.fd, HIDIOCGFEATURE(size), buf)
            return bytes(buf[1:])  # Skip report ID
        except OSError:
            return None
            
    def read_input(self, size: int = 56, timeout: float = 1.0) -> Optional[bytes]:
        """Read an input report"""
        if self.file is None:
            raise RuntimeError("Device not open")
        
        os.set_blocking(self.fd, True)
        try:
            data = self.file.read(size)
            return data
        except Exception:
            return None
            
    def get_status(self) -> Tuple[int, str]:
        """Get device status"""
        data = self.get_feature(0, 8)
        if data:
            status = data[0]
            if status == self.STATUS_STANDBY:
                return status, "STANDBY"
            elif status == self.STATUS_ACTIVE:
                return status, "ACTIVE"
            else:
                return status, "UNKNOWN"
        return 0, "ERROR"
        
    def wake(self) -> bool:
        """Wake up the FOVE headset"""
        # Step 1: Prepare wake
        if not self.set_feature(0, bytes([0x01, 0, 0, 0, 0, 0, 0, 0])):
            return False
        time.sleep(0.1)
        
        # Step 2: Activate
        if not self.set_feature(0, bytes([0xAA, 0, 0, 0, 0, 0, 0, 0])):
            return False
        time.sleep(0.3)
        
        # Verify
        status, name = self.get_status()
        return status == self.STATUS_ACTIVE
        
    def sleep(self) -> bool:
        """Put the FOVE headset to sleep"""
        return self.set_feature(0, bytes([0xCC, 0, 0, 0, 0, 0, 0, 0]))


def find_fove_hidraw() -> Optional[str]:
    """Find the FOVE hidraw device"""
    import glob
    
    for hidraw in glob.glob("/dev/hidraw*"):
        try:
            # Check if this is a FOVE device by reading sysfs
            device_num = hidraw.replace("/dev/hidraw", "")
            vendor_path = f"/sys/class/hidraw/hidraw{device_num}/device/../../idVendor"
            if os.path.exists(vendor_path):
                with open(vendor_path) as f:
                    if f.read().strip() == "2d3c":
                        return hidraw
        except Exception:
            continue
    return None


def monitor_imu(fove: FoveHID, count: int = 100):
    """Monitor IMU data and show statistics"""
    print(f"\nMonitoring {count} IMU frames...")
    print("-" * 60)
    
    nonzero_positions = set()
    frame_count = 0
    start_time = time.time()
    
    for i in range(count):
        data = fove.read_input(56)
        if data:
            frame_count += 1
            # Track non-zero positions
            for j, b in enumerate(data):
                if b != 0:
                    nonzero_positions.add(j)
                    
    elapsed = time.time() - start_time
    fps = frame_count / elapsed if elapsed > 0 else 0
    
    print(f"Frames received: {frame_count}")
    print(f"Time elapsed: {elapsed:.2f}s")
    print(f"Frame rate: {fps:.1f} Hz")
    print(f"Non-zero byte positions: {sorted(nonzero_positions)}")
    
    # Show last frame details
    if data:
        print(f"\nLast frame (hex):")
        print(f"  [00-15]: {data[0:16].hex()}")
        print(f"  [16-31]: {data[16:32].hex()}")
        print(f"  [32-47]: {data[32:48].hex()}")
        print(f"  [48-55]: {data[48:56].hex()}")
        
        # Interpret known bytes
        if len(nonzero_positions) > 0:
            print(f"\nNon-zero bytes interpretation:")
            if 45 in nonzero_positions:
                print(f"  Byte 45: 0x{data[45]:02X} (flag byte, bit 7 = error?)")
            if 46 in nonzero_positions or 47 in nonzero_positions:
                val = struct.unpack('<H', data[46:48])[0]
                print(f"  Bytes 46-47: 0x{val:04X} ({val}) - possibly error code")
            if 48 in nonzero_positions:
                print(f"  Byte 48: 0x{data[48]:02X} (counter/ID?)")


def main():
    parser = argparse.ArgumentParser(description="FOVE 0 HID Control Tool")
    parser.add_argument("--device", "-d", help="HID device path (auto-detect if not specified)")
    parser.add_argument("--wake", "-w", action="store_true", help="Wake up the headset")
    parser.add_argument("--sleep", "-s", action="store_true", help="Put headset to sleep")
    parser.add_argument("--status", action="store_true", help="Show device status")
    parser.add_argument("--monitor", "-m", type=int, default=0, 
                       help="Monitor N IMU frames")
    
    args = parser.parse_args()
    
    # Find device
    device = args.device
    if not device:
        device = find_fove_hidraw()
        if not device:
            print("Error: Could not find FOVE HID device")
            print("Make sure the headset is connected and you have access to /dev/hidraw*")
            sys.exit(1)
        print(f"Found FOVE device: {device}")
    
    try:
        with FoveHID(device) as fove:
            # Show status
            status_code, status_name = fove.get_status()
            print(f"Current status: 0x{status_code:02X} ({status_name})")
            
            # Wake if requested
            if args.wake:
                print("Waking headset...")
                if fove.wake():
                    print("✓ Headset is now ACTIVE")
                else:
                    print("✗ Failed to wake headset")
                    
            # Sleep if requested
            if args.sleep:
                print("Putting headset to sleep...")
                if fove.sleep():
                    print("✓ Headset is now in STANDBY")
                else:
                    print("✗ Failed to sleep headset")
                    
            # Show final status
            if args.wake or args.sleep:
                status_code, status_name = fove.get_status()
                print(f"Final status: 0x{status_code:02X} ({status_name})")
                
            # Monitor IMU
            if args.monitor > 0:
                monitor_imu(fove, args.monitor)
                
    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)
    except PermissionError:
        print(f"Error: Permission denied for {device}")
        print("Try: sudo chmod 666 {device}")
        print("Or add udev rules for persistent access")
        sys.exit(1)


if __name__ == "__main__":
    main()
