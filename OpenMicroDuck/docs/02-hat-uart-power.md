# 02 · Zero Robot HAT, UART2 and power safety

## Physical chain

\`\`\`text
Mac (SSH terminal)       Linux/NVIDIA server (offline training, unrelated to servo bus)
     | Wi-Fi
Radxa ZERO 3W (Debian)
     | UART2_M0, /dev/ttyS2 through 40-pin header
Zero Robot HAT (half-duplex TTL bus transceiver)
     | servo TTL data + verified servo power rail
HD-1910-C001 bus servos (15 joints) + probable IMU-to-servo bridge ID 200
\`\`\`

The board's own USB-C supply and the **servo rail** are not interchangeable. In our test, SSH and \`/dev/ttyS2\` worked with no servo-bus replies until the HAT servo bus was separately powered.

## Electrical precautions

- OpenMicroDuck reference BOM lists a **7.4 V nominal, 2S lithium-ion pack**, **8.4 V fully charged**. This is *not* a recommendation to plug it into any fitting 2-pin socket.
- Identify your **exact HAT PCB revision**, battery-input terminal, marked voltage and polarity, harness pinout and protection circuitry before connecting power. Confirm with a multimeter if qualified.
- **Never apply 7.4 V/8.4 V to Radxa USB-C or the 5 V GPIO rails.** The battery needs the designated HAT/bridge power input only.
- Power off and unplug sources before changing HAT seating, servo connectors, battery wiring or adding a voltmeter in resistance/continuity mode.
- Check for current rating, no pin reversal, no damaged cells, no short circuits, normal temperature. Use a compatible protected pack and proper charger. If unsure, get a competent lab supervisor to check it.
- A broken 3D-printed shell requires avoiding motor activation, \`robotctl robot init\`, movement commands and policy deployment regardless of successful ping.

## UART2: software validation only

\`\`\`bash
ls -l /dev/ttyS2
sudo fuser -v /dev/ttyS2 2>/dev/null
sudo dmesg | grep -Ei 'ttyS2|fiq|uart2' | tail -n 40
grep -A 12 '^\[bus\]' /etc/robot/robotd.toml
\`\`\`

Observed from the actual machine:

\`\`\`text
fe660000.serial: ttyS2 at MMIO 0xfe660000 ... base_baud = 1500000 ... 16550A
[platform] variant = "open_microduck"
[bus] port = "/dev/ttyS2", driver = "hd1910"
\`\`\`

\`base_baud\` is driver metadata; the validated field test sets **1,000,000 bps** explicitly. Likewise, \`Registered FIQ tty driver\` alone **does not demonstrate** a conflict. The existence of the \`ttyS2\` character device does not in isolation prove correct pinmux, HAT circuitry or physical servo power. The successful Ping replies are stronger end-to-end evidence.

The UART2_M0 pin functions are commonly mapped to 40-pin **Pin 8 (TX)** and **Pin 10 (RX)**, with board ground (e.g. Pin 6). Do not connect a single-wire servo bus directly to these CMOS UART signals: the HAT is responsible for the half-duplex electrical interface. Verify your HAT and overlay using board docs; do not alter the bootloader simply because the ping returned zero.

## References

- [Radxa ZERO 3 docs](https://docs.radxa.com/zero/zero3)
- [OpenMicroDuck hardware BOM](https://github.com/JoyandAI/OpenMicroDuck/blob/main/docs/bom.md)
- [OpenMicroDuck servo notes](https://github.com/JoyandAI/OpenMicroDuck/blob/main/docs/servo.md)
