#!/usr/bin/env python3
"""Rewrite the block between <!--MOON:START--> and <!--MOON:END--> in README.md
with tonight's approximate moon phase. Pure standard library: no third-party
requests, no API keys, nothing leaves the repo.

Accuracy is roughly +/- half a day, which is plenty for a profile README.
"""
import math
import re
import sys
from datetime import datetime, timezone

SYNODIC = 29.530588853
# Reference new moon: 2000-01-06 18:14 UTC
REF = datetime(2000, 1, 6, 18, 14, tzinfo=timezone.utc)

PHASES = [
    (0.0,  "New Moon",        "\U0001F311"),
    (1.0,  "Waxing Crescent", "\U0001F312"),
    (6.38, "First Quarter",   "\U0001F313"),
    (8.38, "Waxing Gibbous",  "\U0001F314"),
    (13.76,"Full Moon",       "\U0001F315"),
    (15.76,"Waning Gibbous",  "\U0001F316"),
    (21.14,"Last Quarter",    "\U0001F317"),
    (23.14,"Waning Crescent", "\U0001F318"),
    (28.53,"New Moon",        "\U0001F311"),
]


def moon(now=None):
    now = now or datetime.now(timezone.utc)
    age = ((now - REF).total_seconds() / 86400.0) % SYNODIC
    illum = (1 - math.cos(2 * math.pi * age / SYNODIC)) / 2
    name, emoji = PHASES[0][1], PHASES[0][2]
    for start, n, e in PHASES:
        if age >= start:
            name, emoji = n, e
    return age, illum, name, emoji


def render(now=None):
    age, illum, name, emoji = moon(now)
    now = now or datetime.now(timezone.utc)
    bar_len = 20
    filled = round(illum * bar_len)
    bar = "█" * filled + "░" * (bar_len - filled)
    return (
        f"{emoji} **{name}** · {illum * 100:.0f}% lit · day {age:.1f} of {SYNODIC:.1f}\n\n"
        f"```text\n[{bar}] {illum * 100:.0f}%\n```\n"
        f"<sub>Computed locally by a small script in this repo, last updated "
        f"{now.strftime('%Y-%m-%d')} UTC. Approximate.</sub>"
    )


def main(path="README.md"):
    text = open(path, encoding="utf-8").read()
    pat = re.compile(r"(<!--MOON:START-->)(.*?)(<!--MOON:END-->)", re.S)
    if not pat.search(text):
        sys.exit("MOON markers not found in " + path)
    new = pat.sub(lambda m: f"{m.group(1)}\n{render()}\n{m.group(3)}", text)
    if new != text:
        open(path, "w", encoding="utf-8").write(new)


if __name__ == "__main__":
    main(*sys.argv[1:])
