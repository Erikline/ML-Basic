# 05 · Offline OpenMD reinforcement learning: lab GPU playbook

**Status:** setup and training instructions verified against upstream docs; **not yet executed on our lab GPU**. No motion commands need to be sent to the damaged physical robot.

## Repositories and the correct task

- [JoyandAI/OpenMicroDuck](https://github.com/JoyandAI/OpenMicroDuck): robot design, six ONNX policies, CPU-only Motion Lab. Motion Lab **replays policies**, it is **not** PPO training.
- [JoyandAI/microduck_rl](https://github.com/JoyandAI/microduck_rl): MJLab + MuJoCo Warp + PPO training.
- Use the dedicated HD1910 robot / BAM m6 task \`Mjlab-Velocity-Flat-Backlash-OpenMD\` rather than \`...MicroDuck\` (original XL330).
- Training uses an NVIDIA GPU, normally on Ubuntu x86_64. A macOS laptop can run CPU-only Motion Lab; Radxa is intended for later 50 Hz inference, not large-scale PPO training.
- OpenMD observation/actions: **[1,61] → [1,14]**, with 14 actuated motion joints (mouth not part of network output); separate ID 200 is the likely IMU bridge.

Upstream docs:
- [OpenMicroDuck PPO 训练教程](https://github.com/JoyandAI/microduck_rl/blob/openmd-training/docs/OpenMicroDuck_PPO%E8%AE%AD%E7%BB%83%E6%95%99%E7%A8%8B.md)
- [AutoDL setup and StandUp retraining](https://github.com/JoyandAI/microduck_rl/blob/openmd-training/docs/autodl_standup_retrain_guide.md)
- [Task index](https://github.com/JoyandAI/microduck_rl/blob/develop/docs/OpenMicroDuck_retrain_guide.md)

## Phase A — GPU and storage inventory (no installs yet)

Run **on the lab GPU server, not on Radxa**:

~~~bash
uname -m
nvidia-smi
df -h ~
df -h /mnt/data 2>/dev/null || true
python3 --version
which python3 git
~~~

Confirm lab policy / other users' GPU load. Use a writable project directory with sufficient storage for CUDA wheels and checkpoints; avoid arbitrary \`sudo apt upgrade\` on shared servers. Never publish SSH passwords, keys, private IPs, hostnames, environment secrets or W&B tokens.

## Phase B — fetch the exact OpenMD training branch

Choose a writable filesystem with adequate quota (illustrated as \`$HOME/projects\`; adapt to server policy).

~~~bash
mkdir -p "$HOME/projects"
cd "$HOME/projects"
git clone --single-branch --branch openmd-training https://github.com/JoyandAI/microduck_rl.git
cd microduck_rl
git status --short
git rev-parse --short HEAD
ls scripts/check_openmd_training.py src/mjlab_microduck/tasks/openmd_env_cfg.py vendor/bam/bam/params/hd1910/m6.json
~~~

Pin the actual commit SHA in your run notes. In a shared lab, use the correct conda/module CUDA environment and do not interfere with running jobs.

## Phase C — install and verify training dependencies

~~~bash
# Install uv only if not already present.
command -v uv || (curl -LsSf https://astral.sh/uv/install.sh | sh)
export PATH="$HOME/.local/bin:$PATH"
uv python install 3.12
export UV_HTTP_TIMEOUT=600
bash scripts/autodl_setup.sh --task Mjlab-Velocity-Flat-Backlash-OpenMD
uv pip install --python .venv/bin/python --no-deps -e .
source .venv/bin/activate
uv pip check --python .venv/bin/python
python - <<'PY'
import torch
print("Torch:", torch.__version__, "CUDA:", torch.version.cuda)
assert torch.cuda.is_available(), "CUDA is not available; inspect driver/torch build"
print("GPU:", torch.cuda.get_device_name(0))
print("CUDA tensor:", torch.ones(1, device="cuda").item())
PY
python scripts/check_openmd_training.py
~~~

Look for \`HD-1910 m6 OK\` and correct OpenMD task registration. The upstream install script derives package constraints from \`uv.lock\`; avoid substituting unrelated versions by hand.

## Phase D — smoke-test PPO before a long run

~~~bash
TASK=Mjlab-Velocity-Flat-Backlash-OpenMD
TAG=$(date +%Y%m%d_%H%M%S)
train "$TASK" --env.scene.num-envs 64 --agent.max-iterations 5 \
  --agent.seed 42 --agent.logger tensorboard --agent.run-name "smoke_m6_$TAG"
~~~

Pass if five updates complete, losses/rewards are finite, no \`nan_state\` episodes, logs/checkpoint are generated, and the virtual robot assets load correctly. This is **not yet a trained walking gait**.

## Phase E — full baseline training on approved GPU resources

Upstream illustrative budget (tune after monitoring actual VRAM and throughput):

~~~bash
train "$TASK" --env.scene.num-envs 4096 --agent.max-iterations 10000 \
  --agent.seed 42 --agent.save-interval 250 \
  --agent.logger tensorboard --agent.run-name "walk_m6_$TAG"
~~~

On shared GPUs, first test lower concurrency (e.g. 512/1024 envs) and arrange exclusive or scheduled GPU usage. **VRAM free does not mean compute free**. Log git commit, task ID, seeds, environment count, curriculum, BAM m6 checksum, GPU, driver and dependency versions.

## Phase F — eval, checkpoint selection and export

Locate your run and checkpoint (adjust path to actual experiment directory):

~~~bash
find logs/rsl_rl/openmd_velocity -type f -name 'model_*.pt' | sort -V | tail -10
~~~

After setting \`PT=/absolute/path/to/model_xxxx.pt\`:

~~~bash
TASK=Mjlab-Velocity-Flat-Backlash-OpenMD
PT=/absolute/path/to/model_xxxx.pt  # replace with YOUR checkpoint
play "$TASK" --checkpoint-file "$PT" --num-envs 1 --viewer viser
mkdir -p exports
python scripts/export.py "$TASK" --checkpoint-file "$PT" --num-envs 1 --onnx-file exports/openmd_walk_candidate.onnx
python scripts/check_openmd_training.py --onnx exports/openmd_walk_candidate.onnx
~~~

Export through the provided \`scripts/export.py\` so observation normalization is baked into ONNX. Validate 61D input/14D output, finite action values, and file SHA-256. Track multiple seeds; measure falling, stable walking, command-tracking error, slip, joint limits and cross-randomization robustness. Do not choose by reward alone. No real-hardware tests until the damaged shell is fixed and safety gates in [runtime diagnostics](04-runtime-diagnostics.md) are cleared.

## Phase G — CPU Motion Lab preview (no new training)

On your Mac (or compatible Linux desktop), independently:

~~~bash
git clone https://github.com/JoyandAI/OpenMicroDuck.git
cd OpenMicroDuck/motion-lab
./setup.sh
./run.sh
~~~

The local browser visits \`http://127.0.0.1:18765\`. This runs pre-trained ONNX in CPU MuJoCo, not GPU PPO. It offers visual sanity checks of standing/walking etc. For evaluation of a newly trained \`.pt\`, prefer the matching mjlab task first; Motion Lab has its own modeling assumptions.

## Exit criteria

- [ ] Environment: NVIDIA + CUDA + HD1910 m6 preflight good.
- [ ] 64×5 smoke training completes with valid checkpoint and no NaN.
- [ ] Baseline training runs at an approved GPU budget with saved reproducibility metadata.
- [ ] More than one checkpoint/seed evaluated on consistent physical settings.
- [ ] ONNX exported with normalizer and shape verified.
- [ ] New policy **not** deployed to damaged hardware.
