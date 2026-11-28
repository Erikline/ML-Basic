# 06 · Troubleshooting matrix & observed session

## Actual session — 2026-11-28

**Board:** Radxa ZERO 3W, Debian Bookworm, Zero Robot HAT, FT-HLS HD1910 servos.

**Observed:** \`/dev/ttyS1\` and \`/dev/ttyS2\` were present; no \`ttyUSB\` / \`ttyACM\` device; \`fuser /dev/ttyS2\` empty. Kernel printed \`fe660000.serial: ttyS2 ... 16550A\`. Robot configuration: \`variant = "open_microduck"\`, \`driver = "hd1910"\`, \`port = "/dev/ttyS2"\`.

Before HAT servo power, a full read-only Ping scan at 1 Mbps returned \`Detected IDs: []\` / \`Total: 0\`; sample ID 1/10/11/20/30 all read \`RX: EMPTY\`. After powering the HAT using the correct 7.4 V battery configuration, unchanged scan returned IDs 10–14, 20–24, 30–34, 200 (16 responses).

**Result interpretation:** Powering the servo rail resolved the observed “zero responses” case. Servo motion, torque safety, IMU data quality, policy inference and training remain unverified.

## Symptoms and next checks

| Symptom | Likely areas | Safe first action |
|---|---|---|
| HDMI no signal | Input/cable, OS image lacks desktop, boot failure | Check network / SSH; use 3.3 V UART for boot logs if necessary |
| SSH “Connection closed by ... port 22” | Service/config/remote end closes session | On Radxa check \`systemctl status ssh\`, \`journalctl -u ssh\`, then Mac \`ssh -vvv\` |
| \`/dev/ttyS2\` missing | Device tree / kernel overlay | Inspect \`dmesg\` and board image; do not short pins |
| \`ttyS2\` exists but Ping \`Total: 0\` | Servo power, HAT/half-duplex, pinmux, cable, protocol/baud | **Check servo power first**, then UART wiring and ownership |
| \`Registered FIQ tty driver\` | Kernel registered FIQ driver | Do not infer UART is occupied without more evidence |
| \`robotctl health\` cannot reach sockets | Missing/stopped robot services | Inspect installed binaries, systemd units and config read-only |
| 16 Ping replies but no motion | Ping is not actuation/IMU test | Do not attempt motion with broken shell |
| PPO OpenMD task not listed | Wrong Git branch, missing editable installation | Verify \`python scripts/check_openmd_training.py\` and task ID |
| CUDA OOM in training | Too many concurrent envs or shared GPU load | Reduce env count; obey lab sharing policy |

## Read-only diagnostics bundle (safe with broken shell)

~~~bash
whoami
hostname -I
ls -l /dev/ttyS* 2>/dev/null
sudo fuser -v /dev/ttyS2 2>/dev/null
sudo dmesg | grep -Ei 'ttyS2|fiq|uart2' | tail -n 30
robotctl --help
robotctl version
robotctl health
systemctl status robotd --no-pager -l
ls -lah /opt/robot/daemon/current/bin/
grep -A 12 '^\[bus\]' /etc/robot/robotd.toml
~~~

Keep real IP addresses, passwords and SSH keys out of shared issue reports.
