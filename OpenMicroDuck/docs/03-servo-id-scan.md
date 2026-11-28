# 03 · HD1910 / FT-HLS: read-only servo ID discovery

## Prerequisites

- Radxa ZERO 3W Debian and SSH working.
- Zero Robot HAT seated on the correct 40-pin header.
- Servo bus has **independent power** via the intended HAT power input; verify polarity, wiring, and battery limits before switching it on. Radxa USB-C alone does not establish servo-bus power.
- \`/dev/ttyS2\` maps to the HAT UART2 path, has the correct pinmux, and is not owned by \`robotd\`, a serial console, or another application.
- Confirm \`/etc/robot/robotd.toml\` says \`variant = "open_microduck"\` and \`driver = "hd1910"\`. This script is **not** for original XL330 Dynamixel 2.0 devices.
- Hardware shell is damaged: read-only Ping only. Do not enable torque, set position, change IDs or run robot init.

## 1. Verify the serial path and config (non-mutating)

~~~bash
ls -l /dev/ttyS* /dev/ttyUSB* /dev/ttyACM* 2>/dev/null
sudo fuser -v /dev/ttyS2 2>/dev/null
sudo dmesg | grep -Ei 'fiq|ttyS2|uart2' | tail -n 40
grep -A 12 '^\[bus\]' /etc/robot/robotd.toml
~~~

Note: \`Registered FIQ tty driver\` by itself does not prove a UART2 conflict. \`base_baud = 1500000\` in dmesg is driver metadata; the scan explicitly uses 1,000,000 bps.

## 2. Install only the needed serial Python package (on Radxa, not Mac)

~~~bash
sudo apt update
sudo apt install -y python3-serial
/usr/bin/python3 -c "import serial; print(serial.__version__)"
~~~

Field session used Debian Bookworm package \`python3-serial 3.5-1.1\` and printed \`3.5\`. Installation on Mac is unnecessary; Mac is only the SSH client.

## 3. Execute the scan (non-motion, writes only the PING instruction to the UART)

Copy \`scripts/scan_hd1910.py\` to \`~/scan_hd1910.py\` on the Radxa (e.g. scp from your Mac), then:

~~~bash
sudo /usr/bin/python3 ~/scan_hd1910.py
~~~

The program sends a **single-target Ping instruction** across IDs 0–253 at 1 Mbps, checks checksum and response ID, and prints responding IDs. It does not write position, torque, EEPROM or other control registers. A response alone does not guarantee a physically healthy joint.

## 4. Verified field output (2026-11-28)

~~~text
Scanning /dev/ttyS2 at 1000000 bps
Found servo ID: 10
Found servo ID: 11
Found servo ID: 12
Found servo ID: 13
Found servo ID: 14
Found servo ID: 20
Found servo ID: 21
Found servo ID: 22
Found servo ID: 23
Found servo ID: 24
Found servo ID: 30
Found servo ID: 31
Found servo ID: 32
Found servo ID: 33
Found servo ID: 34
Found servo ID: 200
Detected IDs: [10, 11, 12, 13, 14, 20, 21, 22, 23, 24, 30, 31, 32, 33, 34, 200]
Total: 16
~~~

Per upstream [OpenMicroDuck joint map](https://github.com/JoyandAI/OpenMicroDuck/blob/main/docs/README.md):

| Device ID | Expected joint group |
|---|---|
| 10/11/12/13/14 | Right hip yaw / hip roll / hip pitch / knee / ankle |
| 20/21/22/23/24 | Left hip yaw / hip roll / hip pitch / knee / ankle |
| 30/31/32/33/34 | Neck pitch / head pitch / head yaw / head roll / mouth |
| 200 | Likely IMU-to-servo bridge (responding on bus, not a 16th motion joint) |

Duplicate IDs cannot be distinguished reliably by a shared-bus scan. Verify any discrepancies with each device isolated, powered down before rearranging connections.

## 5. When nothing replies

\`Detected IDs: []\` means **no validated response**, not “all servos are dead”. Check HAT servo power first (this was the real issue in the field session), then connector orientation, half-duplex translator, UART2 pinmux, device ownership, protocol/baud and physical cable continuity. Never brute-force write register values to “test”.
