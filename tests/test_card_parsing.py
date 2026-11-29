#!/usr/bin/env python3
"""Verify sound-card/profile discovery without real audio hardware."""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import control_panel as cp  # noqa: E402

CARDS = """
Card #0
\tName: alsa_card.pci-0000_00_1f.3
\tDriver: module-alsa-card.c
\tProperties:
\t\tdevice.description = "Audio Bawaan"
\t\talsa.card = "0"
\tProfiles:
\t\toutput:analog-stereo: Keluaran Analog Stereo (sinks: 1, sources: 0, priority: 6500, available: no)
\t\toutput:iec958-stereo: Keluaran Digital Stereo (IEC958) (sinks: 1, sources: 0, priority: 38268, available: yes)
\t\tinput:analog-stereo: Masukan Analog Stereo (sinks: 0, sources: 1, priority: 65, available: no)
\t\toff: Mati (sinks: 0, sources: 0, priority: 0, available: yes)
\tActive Profile: output:iec958-stereo
\tPorts:
Card #1
\tName: bluez_card.00_11_22_33_44_55
\tProperties:
\t\tdevice.description = "JBL Flip 5"
\tProfiles:
\t\ta2dp_sink: High Fidelity Playback (A2DP Sink) (sinks: 1, sources: 0, priority: 40, available: yes)
\t\thandsfree_head_unit: Handsfree Head Unit (HFP) (sinks: 1, sources: 1, priority: 30, available: yes)
\tActive Profile: a2dp_sink
\tPorts:
"""


def test_card_profiles():
    original = cp.sh
    cp.sh = lambda command, timeout=4: CARDS if "list cards" in command else ""
    try:
        cards = cp.sound_cards()
    finally:
        cp.sh = original
    assert len(cards) == 2, cards
    assert cards[0]["label"] == "Audio Bawaan"
    assert cards[0]["active"] == "output:iec958-stereo"
    names = [profile["name"] for profile in cards[0]["profiles"]]
    assert "output:analog-stereo" in names
    assert "output:iec958-stereo" in names
    assert "off" in names
    assert "input:analog-stereo" not in names  # no output sink
    analog = next(p for p in cards[0]["profiles"]
                  if p["name"] == "output:analog-stereo")
    assert analog["available"] is False
    assert cards[1]["label"] == "JBL Flip 5"


def test_direct_analog_profile_is_shown():
    original = cp.sh

    def fake_sh(command, timeout=4):
        if "list cards" in command:
            return CARDS
        if "list short sinks" in command:
            return "13\tou_analog_0_0\tx\n"
        return ""

    cp.sh = fake_sh
    try:
        card = cp.sound_cards()[0]
    finally:
        cp.sh = original
    assert card["profiles"][0]["name"] == "__direct__"
    assert card["active"] == "__direct__"
    assert "direct output" in card["profiles"][0]["description"]


def test_set_profile_quotes_names():
    commands = []
    original = cp.sh
    cp.sh = lambda command, timeout=4: commands.append(command) or ""
    try:
        cp.set_card_profile("card with spaces", "output:analog-stereo")
    finally:
        cp.sh = original
    profile_commands = [c for c in commands if "set-card-profile" in c]
    assert len(profile_commands) == 1
    assert "'card with spaces'" in profile_commands[0]


if __name__ == "__main__":
    test_card_profiles()
    test_direct_analog_profile_is_shown()
    test_set_profile_quotes_names()
    print("OK: card profile discovery")
