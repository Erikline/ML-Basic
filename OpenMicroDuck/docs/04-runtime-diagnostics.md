# 04 · Why robotctl works but robotd health is unavailable

## Observed software and state

The machine had \`/usr/local/bin/robotctl\` resolving to a binary under \`/opt/robot/daemon/releases/0.13.3-stable-gate/bin/robotctl\`; \`robotctl version\` printed \`robotctl 0.13.2 rev unknown\`. **The release path and printed binary version differ**; investigate before trying to deploy policies.

\`/opt/robot/daemon/current/bin/\` contained \`robotctl\`, \`robotd\`, \`configd\`, \`updaterd\` and other daemons, but \`systemctl status robotd\` returned \`Unit robotd.service could not be found\`. \`systemctl list-unit-files --all | grep ...\` returned no matching service entries, \`journalctl -u robotd\` returned no entries, and \`robotctl health\` showed missing sockets:

- \`/run/robotd.sock\`
- \`/run/configd.sock\`
- \`/run/updaterd.sock\`

**Interpretation:** the binaries exist, but the service units were not registered/installed and no daemons were listening at the expected sockets. This is not a missing Python servo library and not proof of hardware failure.

## Read-only inspection commands

~~~bash
robotctl --help
robotctl version
robotctl health
readlink -f /usr/local/bin/robotctl
ls -lah /opt/robot/daemon/current/bin/
find /opt/robot/daemon/current -type f \( -name 'robotd.service' -o -name 'configd.service' -o -name 'updaterd.service' \) -print
systemctl list-unit-files --all | grep -Ei 'robotd|configd|updaterd' || true
systemctl status robotd --no-pager -l
sudo journalctl -u robotd -b -n 40 --no-pager
ls -lah /etc/robot
grep -A 15 '^\[bus\]' /etc/robot/robotd.toml
~~~

## No blind service installation

Do **not** invent a minimal \`robotd.service\` or use a random \`ExecStart\` taken from unrelated hardware. The official deployment lifecycle can include environment variables, dependent services, updater logic, runtime libraries, policy paths, udev and hardware initialization. Restoring a unit requires comparing the installed release with the **matching upstream revision** and installation scripts.

Do not run \`sudo systemctl start robotd\`, \`robotctl robot init\`, \`robotctl robot relax\`, policy load or any motion commands until the broken shell is repaired and the mechanism mechanically supported. Start/initialization may touch firmware, torque and joint targets even if the intention is only “health.”

If the goal is **only** to establish bus presence, use the isolated read-only Ping script while \`robotd\` is stopped; it successfully confirmed 16 replies during this field test.

## After physical repair: acceptance gates

1. Verify safe mechanics, power, polarity, joint orientation, free range and absence of obstructions.
2. Restore **version-matched** daemon services according to project scripts.
3. Confirm all 15 joints and ID 200, battery telemetry, IMU orientation and per-joint positions; compare to the physical assembly.
4. Verify policy ONNX shape, model provenance, action scaling and HOME joint order; only then attempt supported actuator enable and progressively bounded movement.
5. Keep an accessible emergency stop / power disconnect and a mechanical stand that cannot drop the robot when torque changes.

Official context: [runtime architecture](https://github.com/pollen-robotics/microduck/blob/main/docs/design/robotd-design.md), [OpenMicroDuck architecture](https://github.com/JoyandAI/OpenMicroDuck/blob/main/docs/architecture.md).
