#!/usr/bin/env python3
"""Verify sink discovery without needing real audio hardware."""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import control_panel as cp  # noqa: E402

SAMPLE = """
Sink #0
\tState: RUNNING
\tName: alsa_output.pci-0000_00_1f.3.analog-stereo
\tDescription: Built-in Audio Analog Stereo
\tMute: no
\tVolume: front-left: 45875 /  70% / -9.00 dB,   front-right: 45875 /  70% / -9.00 dB
\t        balance 0.00
\tActive Port: analog-output-speaker
\tProperties:
\t\tdevice.icon_name = "audio-card-analog"
Sink #2
\tState: IDLE
\tName: bluez_sink.00_11_22_33_44_55.a2dp_sink
\tDescription: JBL Flip 5
\tMute: yes
\tVolume: front-left: 32768 /  50% / -18.06 dB,   front-right: 32768 /  50% / -18.06 dB
\tActive Port: output-a2dp
\tProperties:
\t\tdevice.icon_name = "audio-card-bluetooth"
Sink #3
\tState: SUSPENDED
\tName: alsa_output.pci-0000_01_00.1.hdmi-stereo
\tDescription: HDMI Audio [GeForce GTX 1650]
\tMute: no
\tVolume: front-left: 65536 / 100% / 0.00 dB,  front-right: 65536 / 100% / 0.00 dB
\tActive Port: hdmi-output-0
"""

REPLIES = {
    "pactl list sinks": SAMPLE,
    "pactl get-default-sink": "bluez_sink.00_11_22_33_44_55.a2dp_sink",
    "pactl list short sink-inputs":
        "12\t0\t3\tmodule-alsa-card.c\ns16le 2ch 44100Hz\nRUNNING\n"
        "13\t0\t3\tx\nRUNNING\n",
}


def with_output(replies):
    original = cp.sh
    cp.sh = lambda command, timeout=4: replies.get(command, "")
    return original


def test_multiple_sinks():
    original = with_output(REPLIES)
    try:
        sinks = cp.sound_sink_info()
    finally:
        cp.sh = original
    assert len(sinks) == 3, sinks
    assert sinks[0]["volume"] == 70 and sinks[0]["playing"] == 2
    assert sinks[0]["port"] == "analog-output-speaker"
    assert sinks[1]["muted"] and sinks[1]["is_default"]
    assert sinks[1]["icon"] in cp.SINK_ICONS["bluetooth"]
    assert sinks[2]["icon"] in cp.SINK_ICONS["hdmi"]
    assert not sinks[2]["is_default"]


def test_no_sinks():
    original = with_output({})
    try:
        assert cp.sound_sink_info() == []
        assert cp.default_sink_name() == ""
    finally:
        cp.sh = original


def test_legacy_default_sink():
    replies = dict(REPLIES)
    replies["pactl get-default-sink"] = ""
    replies["pactl info"] = "Server Name: pulseaudio\nDefault Sink: Sink #3\n"
    original = with_output(replies)
    try:
        assert cp.default_sink_name() == "Sink #3"
    finally:
        cp.sh = original


if __name__ == "__main__":
    test_multiple_sinks()
    test_no_sinks()
    test_legacy_default_sink()
    print("OK: sink discovery")
