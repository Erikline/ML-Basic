# OpenMicroDuck · Radxa Zero 3W Bring-up & Offline RL Notebook

> An independent, reproducible field notebook for the JoyandAI/OpenMicroDuck build. Status: hardware communication verified; policy training **not yet executed**. Updated 2026-11-28. This is not an official upstream guide.

## Current status: measured on the actual robot

| Milestone | Status | Evidence |
|---|---|---|
| Radxa ZERO 3W Debian boots | ✅ | Debian shell and SSH access obtained |
| Mac → Radxa SSH | ✅ | Interactive \`radxa@radxa-zero3\` prompt |
| UART2 device | ✅ | \`/dev/ttyS2\` at \`fe660000.serial\`, 16550A |
| OpenMicroDuck runtime | ⚠️ partial | \`robotctl\` present; \`robotd\` binary present, systemd unit absent |
| Zero Robot HAT bus | ✅ | Config \`variant = "open_microduck"\`, \`driver = "hd1910"\`, \`port = "/dev/ttyS2"\` |
| All 15 servo IDs | ✅ | 10–14, 20–24, 30–34 responded to read-only Ping at 1 Mbps |
| IMU bridge address | ✅ bus response | ID 200 responded; no functional IMU validation yet |
| RL training | ⏳ | Planned on separate NVIDIA GPU Linux server |
| Physical motion | ⛔ deferred | Robot shell is damaged; **do not initialize or actuate joints** |

**Important finding:** Before connecting the correct 7.4 V 2S battery to the HAT servo power input, Ping discovered zero devices. After correct servo-bus power, the same script discovered 16 responding IDs (15 joint servos + probable IMU bridge). This is evidence for missing power as the prior root cause, not proof of locomotion readiness.

## Contents

1. [Debian bring-up, networking & SSH](docs/01-radxa-debian-ssh.md)
2. [Zero Robot HAT, UART2 & power safety](docs/02-hat-uart-power.md)
3. [Reproducible read-only HD1910 ID scan](docs/03-servo-id-scan.md) + [Python script](scripts/scan_hd1910.py)
4. [Runtime diagnosis: robotctl, robotd, systemd](docs/04-runtime-diagnostics.md)
5. [Offline OpenMD PPO training on an NVIDIA GPU](docs/05-offline-rl-training.md)
6. [Troubleshooting and field evidence](docs/06-troubleshooting.md)
7. [Agent execution plan / reusable Prompt](prompts/agent-execution-plan.md)

## Which repository does what?

- [JoyandAI/OpenMicroDuck](https://github.com/JoyandAI/OpenMicroDuck): hardware, docs, six deployable HD1910 ONNX policies, and CPU-only Motion Lab replay.
- [JoyandAI/microduck_rl](https://github.com/JoyandAI/microduck_rl): actual PPO training project; use an **OpenMD** task, not an original MicroDuck/XL330 task.
- [OpenMD Chinese PPO guide](https://github.com/JoyandAI/microduck_rl/blob/openmd-training/docs/OpenMicroDuck_PPO%E8%AE%AD%E7%BB%83%E6%95%99%E7%A8%8B.md): authoritative training recipe.
- [Official OpenMD task index](https://github.com/JoyandAI/microduck_rl/blob/develop/docs/OpenMicroDuck_retrain_guide.md): task → robot model mapping.

## Architecture

Mac terminal → Wi-Fi/SSH → Radxa ZERO 3W (Debian) → /dev/ttyS2 → Zero Robot HAT (half-duplex) → HD1910 servo bus (+ IMU bridge).

Independent offline pipeline: NVIDIA Linux server → MJLab/MuJoCo Warp + BAM HD1910 m6 + PPO → checkpoint (.pt) → official export script → ONNX (61 observations → 14 actions; 50 Hz runtime only after physical repair and safety validation).

## Safety and provenance

- This repository records **completed observations** separately from **proposed tests**. It does not claim that a PPO training run has completed.
- Keep the physical robot unpowered for training. A broken mechanical shell means no \`robotctl robot init\`, no joint torque/motion experiments, and no policy-on-hardware tests.
- Never connect 7.4–8.4 V to Radxa USB-C/5V GPIO pins. Verify battery connector polarity and HAT revision before applying power. Remove power before rewiring.
- Do not store Wi-Fi passwords, SSH keys, token strings, private hostnames, or public-facing server credentials in Git.
- These notes were prepared from an actual 2026-11-28 terminal session and cross-checked against upstream repository documentation. Command outputs may differ by image and runtime version.
