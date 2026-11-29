# OU Quick Settings

**Version:** 0.1.2

Android-style quick settings panel that lives in the XFCE system tray on OU OS.

## What it does

A tray icon sits in the notification area. Left-click it to pop up a panel
with a live clock (HH:MM:SS) + date, four tiles, a volume slider for the
default output, and a list of every output device the sound server detects:

| Tile | Action | Backend |
|------|--------|---------|
| Wi-Fi | enable/disable radio, shows active connection | `nmcli radio wifi` |
| LAN | connect/disconnect Ethernet, shows IPv4 address | `nmcli device` |
| Bluetooth | power adapter on/off, shows connected device count | BlueZ D-Bus (`gdbus`) |
| Sound | mute/unmute, volume slider | `pactl` |

Right-click any tile for its detail menu:

- **Wi-Fi** – turn the radio on/off, pick a network from the scanned list to connect
- **Bluetooth** – power on/off, **Search Devices** to scan for nearby devices
  (with Connect / Pair / Disconnect actions), per-device Connect / Disconnect submenu
- **LAN** – connect/disconnect Ethernet, activate/deactivate saved connections
- **Sound** – mute/unmute, volume presets, and per-device submenus to select
  the default output, mute/unmute or set the volume of each detected sink

### Output devices

The panel lists every sink currently exposed by PulseAudio/PipeWire — built-in
speakers, headphones, USB audio, HDMI/DisplayPort and Bluetooth headsets — so
the controls always match the user's actual hardware. Devices are rediscovered
on every refresh, so hot-plugged outputs appear and vanished ones disappear
without a restart. Each row shows a hardware-type icon, the device name, a
`DEFAULT` badge, a "playing streams" count, a mute button, an independent
volume slider and a **Use** button that makes that sink the default (existing
streams are moved to it too). The slider at the top always controls the current
default output. The list grows to show every detected device and only scrolls
when the panel would not fit on screen.

### Sound card profiles

A sink only exists for the profile currently active on its card. The panel
therefore also lists each detected sound card with a profile selector: switch
the internal card from Digital Stereo (IEC958) to **Analog Stereo** (or a
Bluetooth card between A2DP and Handsfree) and the corresponding output device
appears in the list above immediately. Profiles whose jack is not detected are
marked "no jack" but can still be selected if you want to force them.

On machines whose analog jack detection is broken, PulseAudio refuses to make
the profile-managed analog sink the default. Selecting it with **Use** then
automatically creates a direct `module-alsa-sink` for the same hardware (with
no jack-detection restriction), makes that the default and moves active
streams to it. Choosing another card profile later removes that direct sink
first, so the device is free for the profile-managed sink.

Right-click the tray icon for **Open panel** / a **Theme** submenu /
**Quit**. Theme defaults to **Follow OU Setting** (the day/night switch in
OU Setting / XFCE); you can force **Dark** or **Light** there.
`Esc`, the ✕ button, or clicking anywhere outside the panel closes it.
Clicking the tray icon again toggles it.

Left-click the clock or date to show/hide a month calendar above the tiles.
Click it again to close; `Esc` closes the calendar first, then the panel.

State refreshes every 3 seconds and immediately after each action.

## Icons

All panel, device and tray icons are bundled as SVG files under `assets/`
instead of being looked up from the system icon theme. They therefore look
identical in Light, Dark and Follow OU Setting modes and on icon themes with
different or incomplete icon sets.

## Startup volume

At startup every sink the sound server exposes — hardware (built-in, USB,
HDMI, Bluetooth) and virtual (null, loopback) — is set to **30%**. Mute states
are left untouched; you can change any device afterwards with its slider.

## Auto-detection

The panel discovers everything at runtime: sinks (built-in, USB, HDMI,
Bluetooth), sound cards and their profiles, the current default output,
hardware type from sink/port names, and the number of active streams. Rows are
rebuilt when devices are added or removed, so hot-plugging needs no restart.
When a direct analog sink is created, ALSA's `Master` control is also raised to
100% so boards that ship with it attenuated do not stay quiet.

This requires a PulseAudio-compatible `pactl` (PulseAudio or PipeWire's
PulseAudio layer). Plain-ALSA-only or JACK-only setups are not enumerated.

## Opacity

The popup background opacity is controlled from **OU Setting > Opacity >
Quick settings opacity**. The value is stored at `/quick-settings/opacity` on
the `xfce4-panel` xfconf channel and is applied automatically without a restart.

## Installed location in OU OS

In the OU OS live ISOs the application is installed at
`/opt/ou-control-panel/` and the launcher in this directory points to
`/opt/ou-control-panel/launch.sh`. Debian packages install to
`/usr/share/ou-quick-settings/` instead; both use the same source files.

## Run

```sh
./launch.sh
```

The Debian package installs its autostart entry to
`/etc/xdg/autostart/ou-quick-settings.desktop`. OU OS images instead seed
`~/.config/autostart/` from `/etc/skel`; only one of those should be present
in a given image, otherwise two tray instances start on login.

## Image build

```sh
PKGDIR=/opt/ou-control-panel sh packaging/build_deb.sh 0.1.2
```

This generates a launcher whose `Exec=` line matches the chosen `PKGDIR`.
Run `sh packaging/check.sh` to verify source, version seeds and the built
launcher.

## Requirements

GTK 3 (`python3-gi`), XFCE notification area plugin, `nmcli`, `gdbus`,
`bluetoothctl`, `pactl`.
