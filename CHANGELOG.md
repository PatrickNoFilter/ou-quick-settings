# Changelog

## 0.1.2 (2026-11-29)

- At startup every detected sink (hardware and virtual) is set to 30% volume;
  mute states are preserved.
- All tile, device and tray icons are now bundled SVGs loaded from `assets/`,
  so they no longer change or disappear when the user switches icon/GTK theme.

- New "Output devices" section in the panel: every sink detected on the user's
  hardware (built-in, headphones, USB, HDMI/DisplayPort, Bluetooth) is listed
  with a hardware-type icon, device name, default badge, playing-stream count,
  per-device mute button and independent volume slider.
- Each row has a **Use** button that makes that sink the default and moves
  active streams to it; the list is rebuilt on hotplug, grows to show every
  detected device and scrolls only when the screen is too short.
- The main slider and tray tooltip now follow the active output device, with
  drag-safe refresh so periodic updates do not fight the user.
- Sound right-click menu now offers per-device default/mute/volume submenus.
- New **Sound card profiles** section: pick Analog Stereo, Digital (IEC958),
  HDMI or Bluetooth A2DP/HFP per card, so outputs that do not exist under the
  current profile (e.g. analog when the card is in S/PDIF mode) can be enabled.
- Selecting an analog output whose card profile is marked unavailable now
  falls back to a direct `module-alsa-sink` on the same hardware, because
  PulseAudio refuses to default to a sink from an unavailable profile.
- When a direct analog sink is created, ALSA `Master` is raised to 100% so
  boards with an attenuated master control do not stay quiet.
- Docs updated for the hardware-driven output selection.

## 0.1.1 (2026-11-28)

- Image builds: `PKGDIR` can be set to `/opt/ou-control-panel` so the generated
  launcher matches the path OU OS ISOs actually use; `OUT` and `STAGE` can also
  be redirected for clean staging.
- Packaging: add `packaging/check.sh` to verify syntax, version seeds and the
  generated `Exec=` line in the built .deb.
- Docs: state the real autostart locations (`/etc/xdg/autostart` for packages,
  `~/.config/autostart` from `/etc/skel` in images) and document the image build.

## 0.1.0 (2026-11-28)

- Release: click-away hole alignment and calendar resize fix.
