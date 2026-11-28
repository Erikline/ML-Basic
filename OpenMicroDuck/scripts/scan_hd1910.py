#!/usr/bin/env python3
"""Read-only Ping discovery for OpenMicroDuck HD1910 / FT-HLS on UART2.

Scans 0..253 at 1 Mbps. Never writes servo parameters or motion commands.
Requires: python3-serial; correct HAT power/polarity; no other bus owner.
This script was exercised on a powered Zero Robot HAT with 16 responding IDs.
"""
import time

import serial

PORT = "/dev/ttyS2"
BAUD = 1_000_000


def ping(ser, sid):
    """Return True only on a validated, non-echo FT-HLS status packet."""
    packet = bytes([0xFF, 0xFF, sid, 2, 1, (~(sid + 3)) & 0xFF])
    ser.reset_input_buffer()
    ser.write(packet)
    ser.flush()

    data = bytearray()
    deadline = time.monotonic() + 0.03

    while time.monotonic() < deadline:
        data.extend(ser.read(64))
        while len(data) >= 4:
            start = data.find(b"\xFF\xFF")
            if start < 0:
                data.clear()
                break
            if start:
                del data[:start]
            if len(data) < 4:
                break

            length = data[3]
            if length < 2 or length > 32:
                del data[0]
                continue
            total = length + 4
            if len(data) < total:
                break
            frame = bytes(data[:total])
            del data[:total]

            # FT-HLS status frame checksum sum(bytes from ID onward) == 0xFF
            if (frame != packet
                    and frame[2] == sid
                    and sum(frame[2:]) % 256 == 255):
                return True
    return False


def main():
    found = []
    with serial.Serial(PORT, BAUD, timeout=0.003, write_timeout=0.1) as ser:
        print(f"Scanning {PORT} at {BAUD} bps")
        for sid in range(254):
            if ping(ser, sid):
                print(f"Found servo ID: {sid}", flush=True)
                found.append(sid)
    print("\nDetected IDs:", found)
    print("Total:", len(found))


if __name__ == "__main__":
    main()
