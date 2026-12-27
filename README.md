# Chad’s Motor Controller · v0.6.0-beta.3

Control one brushed DC gearmotor from Falcon Player’s Status page or a two-row xLights sequence. For rotating props such as signs, Christmas displays and horns. **Supervised bench testing only.** This beta has no speed sensor, home position, limit switches or mechanical stop detection. Percentages describe PWM duty, not measured RPM.

**[Parts, supplier links and wiring diagram](docs/Parts.md)** · [Download the Blender drive layout](https://raw.githubusercontent.com/JerryJewell/Chad-s-FPP-Motor-Controller/main/docs/DriveLayout.blend)

## Bench wiring

Disconnect power before wiring. Secure the motor, leave the shaft unloaded for first tests and keep people clear. Provide a physical motor-power disconnect within reach and appropriate overcurrent protection. Check stall current against the driver, wiring and supply ratings. The software Emergency Stop commands zero PWM. It cannot guarantee a physical stop or protect against a computer or driver failure.

| Raspberry Pi 3 B+ header | Cytron MD10C-R3 |
|---|---|
| Physical 12, BCM 18 | PWM, 500 Hz |
| Physical 16, BCM 23 | DIR |
| Physical 6, ground | Signal GND |

Use sign-magnitude control. Connect the 12 V DC motor supply to the driver power terminals observing polarity, and the brushed gearmotor leads to the two motor output terminals. Power the Pi separately over USB. Never put 12 V on the Pi header. See the [MD10C Rev 3 manual](https://www.robot-maker.com/shop/img/cms/348%20-%20Driver%20MD10C%20Cytron/MD10C%20Rev3-0%20Users%20Manual.pdf). Forward depends on motor wiring. No encoder or Hall connection is used.

## Installation

Test platform was FPP 10.6 in Player mode, Developer UI level, wired Ethernet, PiCap removed and pixel strings disabled. Reserve both pins exclusively for this service. Check for audio, cape, GPIO and other output conflicts. Use an isolated trusted network. DDP carries no authentication. Keep FPP off the public internet and change default credentials.

### FPP 10.6 Plugin Manager

1. Back up FPP, stop playback, disable sequence control and disconnect motor power. Do this before updates and removal too.
2. Set the UI level to Developer. Open **Plugin Manager** and paste this address into the plugin search field.

   https://github.com/JerryJewell/Chad-s-FPP-Motor-Controller

3. Load the URL, check the source and permissions, then select **Install**. This is a user-supplied URL. The plugin is not listed in the default catalog. If a previous manual copy already occupies fpp-Horn, back it up outside the plugins folder before a fresh install.
4. Refresh Status and verify the controller is ready with PWM off. Keep motor power disconnected while checking channels. The installer leaves existing channel mappings untouched. Configure sequence channels separately below.
5. For a URL installation, use Plugin Manager to check for updates or uninstall. Settings persist after removal.

### Shell alternative

From the FPP shell as the fpp user, run each step only after the previous one succeeds. The folder name must be **fpp-Horn**. If it already exists, back it up and review the existing installation before proceeding.

```sh
cd /home/fpp/media/plugins
git clone https://github.com/JerryJewell/Chad-s-FPP-Motor-Controller.git fpp-Horn
cd fpp-Horn
python3 -m unittest discover -s tests
sudo bash scripts/fpp_install.sh
systemctl status horn-motor --no-pager
```

The installer checks gpiozero and lgpio, installs missing packages and enables the horn-motor systemd service. Refresh the FPP page. Look under **Status/Control → Chad’s Motor Controller** for timed tests and sequence arming. Check for the version on Status.

## Manual operation

With the shaft clear and the physical cutoff in reach, apply motor power and try a short timed test. Stop if the motor stalls. On Status, select Forward, Reverse or Opposite and press Start for continuous operation. Adjust Speed while running. Keep the page open for the manual heartbeat. Loss of contact for about five seconds starts a ramp down. Stop ramps down. Emergency Stop cuts PWM immediately. Wait for the shaft to stop and the display to say ready before starting again. Opposite chooses the other direction at the next start. There is no automatic reversal.

## Motor settings

Expand **Motor settings** on the plugin page. Save while disarmed and ready. When upgrading, rerun the installer with motor power disconnected to enable persistent settings in /var/lib/horn-motor/settings.json. Uninstall retains this file. Check limits and direction before reusing a controller on a new prop.

| Control | Default | Range |
|---|---|---|
| Ramp up / ramp down | 2 s each | 0.1–30 s each |
| Restart delay after zero PWM | 3 s | 0–60 s |
| Minimum running PWM | 0% | 0–maximum |
| Maximum PWM | 100% | 1–100% |
| Invert direction | Off | Swaps Forward and Reverse |

Nonzero targets are clamped to the limits. Zero always requests a stop. Ramps can pass below the minimum. Timed tests cap each ramp at one third of the selected duration. The restart delay covers all restarts. Choose a delay longer than the observed coast time with the actual load. No sensor verifies a full stop.

## Sequence setup

Status shows **Manual Control** or **Sequence Control**. On the motor page, **Enable Sequence Control** allows xLights or FPP to drive the motor. **Disable Sequence Control** ramps down and returns to manual operation. The timeout and Stop also disable sequence control.

Use a dedicated test Pi. Reserve channels 1–3. The two-row sequence writes channels 1 and 2. Leave channel 3 unused at zero for compatibility with the three-byte receiver. Other show data on these channels could move the motor. Keep motor power disconnected until you have checked the monitor.

On a blank Ethernet bench setup, run `python3 scripts/setup_bench.py` from the plugin directory and restart FPPD. This optional helper creates three config files and declines if any already exists. For an existing setup, compare [the settings](scripts/setup_bench.py) and configure through FPP without replacing other outputs.

- Enable universe input for live DDP, with timeout 300 ms. The bench had no individual E1.31 universes.
- Enable universe output on eth0 with channels 1–3 and no destination universes. Under Other outputs add Generic UDP to 127.0.0.1 port 39187, start 1, count 3, payload `{data}` only. Disable duplicate suppression and monitoring for this output. Restart FPPD.
- Use one source at a time. The service accepts two bytes or the legacy three bytes. This configuration forwards three raw bytes to the local service for either incoming xLights data or local playback.

### Edit two rows in xLights

Copy [HornRows](examples/HornRows) to its own show directory. Open that folder in xLights. Under Controllers replace 192.0.2.1 with your Pi address and save. Keep DDP channels 1–3, Keep Channel Numbers enabled and duplicate suppression off. Open HornRows.xsq. The original HornBench folder is a legacy RGB test. Use HornRows for new sequences.

Use white **On** effects with equal Start and End intensities. Enter percentages directly.

| Row | Channel | Intensity |
|---|---|---|
| Speed | 1 | Blank or 0% ramps down. Use 20% for the first run. |
| Direction | 2 | Blank for Forward, 50% for Reverse, 100% for Opposite |

Use step changes for Direction. Hold Speed at 20% and change Direction from blank to 50% to request reverse. The controller ramps down, waits, then ramps up toward the latest requested speed while the cue continues. There is no required blank gap. With defaults allow about seven seconds to reach full requested reverse speed. A short cue may end before restart. Opposite switches once when the cue starts. Keep Emergency Stop on FPP. A nonzero legacy third byte still cuts PWM and disarms.

| Seconds | Speed | Direction | Expected monitor bytes |
|---|---|---|---|
| 0–2 | blank | blank | 0,0,0 |
| 2–5 | 20% | blank | 51,0,0 |
| 5–7 | 15% | blank | 38,0,0 |
| 7–13 | blank | blank | 0,0,0 |
| 13–16 | 20% | 50% | 51,128,0 |
| 16–22 | blank | blank | 0,0,0 |

### Play directly from xLights

Render All and Save. Confirm only the intended Pi is targeted. Enable Output to Lights and play from zero disarmed with motor power disconnected. Verify the monitor matches the table including the unused zero byte. The FSEQ contains two channels. Ensure FPP supplies zero on the reserved third channel. Stop playback. When clear, restore motor power, click **Enable Sequence Control**, confirm and play from the beginning within 30 seconds. Press Stop to disarm after playback. Turn off Output to Lights.

### Play from FPP

With xLights output off, upload the rendered HornRows.fseq through FPP File Manager. Confirm it appears under Sequences. Test once disarmed. Arm again and start the sequence from zero using FPP. The bench used this command in the Pi shell after arming.

```sh
curl -s localhost/api/sequence/HornRows.fseq/start/0
```

Arming requires an initial zero-speed frame. Zero speed cancels a pending restart. Idle arming expires after 30 seconds. A gap of 0.65 seconds in local motor packets while running triggers a ramp down. Repeated stale packets can defeat this timeout. A stopped stream can show **No signal** while the motor service remains ready. Press Stop to disarm before manual control.

## Verification and troubleshooting

On FPP 10.6 with xLights 2026.23, the original HornBench RGB test via both live DDP and standalone playback of the 440-frame file produced controller readings of 20% forward, 15% forward, 20% reverse and PWM off. The revised HornRows example was checked against all 440 rendered frames offline. The 0.6 beta was tested separately with 330 two-byte packets sent locally on the Pi. A direct reversal at 20% produced two seconds of ramp down, three seconds at zero and two seconds of ramp up. End-to-end HornRows playback remains unverified. These are software readings. Physical rotation and stopping distance require observation. Ten unit tests cover controller logic. The example uses a placeholder address and requires rendering.

- No frames during live playback? Check the bulb, DDP address, universe input and FPP packet statistics. If both paths fail, check Generic UDP and channel numbering. A blank render can send all zeros.
- Service offline? Run `journalctl -u horn-motor -n 40 --no-pager`. Resolve pin conflicts with motor power disconnected.
- To remove, disconnect motor power, run `sudo bash scripts/fpp_uninstall.sh` from the plugin directory, move the plugin folder out of plugins and restore the backed-up channel configuration. The uninstaller leaves channel settings intact.

Report issues with Pi model, FPP and xLights versions, playback path, monitor values and observed behavior. Remove private network details. The optional [voice changer](https://github.com/JerryJewell/fpp-RobotVoice) is independent.
