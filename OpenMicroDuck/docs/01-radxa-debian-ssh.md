# 01 · Radxa ZERO 3W: Debian, networking & SSH

This field guide assumes a Radxa ZERO 3W booted into Debian Bookworm, with keyboard/HDMI initially available. The macOS laptop is the **SSH client**, not the runtime machine.

## Boot and network

1. Flash the correct board-compatible system image to a microSD using balenaEtcher (confirm the target disk first). Avoid overwriting existing media until it is backed up.
2. Power Radxa from a correct **5 V** supply, according to the board power documentation. HDMI output alone does not prove a successful or unsuccessful boot; some images are headless.
3. From a local Debian terminal on the board, bring up Wi-Fi. If \`nmtui\` is installed, \`sudo nmtui\` → **Activate a connection**. Use the *same LAN* as the Mac. Otherwise check \`nmcli\`, \`ip a\` and the router's DHCP clients.
4. On Radxa, discover address and login name:

~~~bash
whoami
hostname -I
ip -brief address
~~~

5. Install/enable SSH **on Radxa** if needed:

~~~bash
sudo apt update
sudo apt install -y openssh-server
sudo systemctl enable --now ssh
systemctl status ssh --no-pager -l
~~~

6. On the Mac, connect with the actual values (example IP is **not** the saved device address):

~~~bash
ssh radxa@<RADXA_IP>
~~~

On first login verify the host fingerprint before accepting it, and use your Debian password. There is **no** need to install servo SDKs on macOS.

## SSH troubleshooting

If SSH says \`Connection closed by <IP> port 22\`, the remote end accepted transport then closed it; do not assume Wi-Fi failure. On Radxa check:

~~~bash
hostname -I
whoami
sudo systemctl status ssh --no-pager -l
sudo journalctl -u ssh -b -n 40 --no-pager
sudo ss -lntp | grep ':22'
~~~

On Mac:

~~~bash
ssh -vvv <USERNAME>@<RADXA_IP>
~~~

If the command \`ssh\` is absent on Debian, install \`openssh-server\`. If \`sshd -t\` reports errors, fix those before restarting the service. Do not expose the board's SSH port to the public internet for this experiment.

## Distinguish machines

- \`(base) ...@Mac ... %\` is a command run on the Mac.
- \`radxa@radxa-zero3:~$\` is a shell **on the Radxa**.
- \`python3-serial\`, \`/dev/ttyS2\` and \`robotctl\` diagnostics run **on Radxa**.
- GPU PPO training is a third environment, an independent Linux NVIDIA server; **do not train on the physical robot**.

## References

- [Radxa ZERO 3 documentation](https://docs.radxa.com/zero/zero3)
- [OpenMicroDuck](https://github.com/JoyandAI/OpenMicroDuck)
