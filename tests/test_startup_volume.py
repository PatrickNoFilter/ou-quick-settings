#!/usr/bin/env python3
"""Verify the startup default is applied to every sink."""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import control_panel as cp  # noqa: E402


def test_startup_volume_all_sinks():
    commands = []
    original = cp.sh
    cp.sh = lambda command, timeout=4: (
        "0\tbuiltin\tx\n1\tbluez_sink.00_11\tx\n2\tou_analog_0_0\tx\n"
        if "list short sinks" in command else commands.append(command) or "")
    try:
        cp.set_all_sinks_volume(cp.STARTUP_VOLUME)
    finally:
        cp.sh = original
    volumes = [c for c in commands if "set-sink-volume" in c]
    assert len(volumes) == 3, volumes
    assert "builtin 30%" in volumes[0]
    assert "bluez_sink.00_11 30%" in volumes[1]
    assert "ou_analog_0_0 30%" in volumes[2]


if __name__ == "__main__":
    test_startup_volume_all_sinks()
    print("OK: startup volume")
