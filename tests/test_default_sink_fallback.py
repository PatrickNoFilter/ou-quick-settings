#!/usr/bin/env python3
"""Verify the fallback that makes an unavailable analog sink usable."""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import control_panel as cp  # noqa: E402

SINKS = """
Sink #6
\tName: alsa_output.pci-0000_00_1f.3.analog-stereo
\tDescription: Audio Bawaan Analog Stereo
\tProperties:
\t\talsa.card = "0"
\t\talsa.device = "0"
"""
CARDS = """
Card #0
\tName: alsa_card.pci-0000_00_1f.3
\tProperties:
\t\talsa.card = "0"
"""


def test_fallback_creates_direct_sink():
    commands = []
    loaded = [False]
    original_sh, original_argv = cp.sh, cp.argv

    def fake_sh(command, timeout=4):
        commands.append(command)
        if "get-default-sink" in command:
            return "ou_analog_0_0" if loaded[0] else "bluetooth_sink"
        if "list sinks" in command and "short" not in command:
            return SINKS
        if "list short sinks" in command:
            if loaded[0]:
                return "13\tou_analog_0_0\tx\n"
            return "6\talsa_output.pci-0000_00_1f.3.analog-stereo\tx\n"
        if "list cards" in command:
            return CARDS
        if "list short sink-inputs" in command:
            return "12\t6\t3\tx\n"
        return ""

    def fake_argv(args, timeout=4):
        commands.append(" ".join(args))
        if "load-module" in args and "module-alsa-sink" in args:
            loaded[0] = True
            return "42"
        return ""

    cp.sh, cp.argv = fake_sh, fake_argv
    try:
        cp.set_default_sink("alsa_output.pci-0000_00_1f.3.analog-stereo")
    finally:
        cp.sh, cp.argv = original_sh, original_argv

    load = next(c for c in commands if "module-alsa-sink" in c)
    assert "device=hw:0,0" in load
    assert "sink_name=ou_analog_0_0" in load
    assert any(c.startswith("pactl set-default-sink ou_analog_0_0")
               for c in commands)
    assert any("move-sink-input 12 ou_analog_0_0" in c for c in commands)
    assert any("set-card-profile" in c and "off" in c for c in commands)


if __name__ == "__main__":
    test_fallback_creates_direct_sink()
    print("OK: analog default fallback")
