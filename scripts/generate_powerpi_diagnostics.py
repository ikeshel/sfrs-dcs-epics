#!/usr/bin/env python3
"""Generate the read-only Phoebus PowerPi diagnostics display."""

# Author: i.keshelashvili@gsi.de

import argparse
from pathlib import Path

from generate_scifi_lv_displays import (
    GREEN, MUTED, RED, WHITE, card_background, color, display, font, label,
    numeric_readback, prop, save, widget,
)


DISPLAY = "POWERPI_DIAGNOSTICS.bob"
COLUMNS = (
    ("LV service", "LV:SERVICE_ACTIVE", 98, ("Inactive", "Active", True)),
    ("Heartbeat age", "LV:HEARTBEAT_AGE", 114, 0),
    ("Uptime", "UPTIME", 112, 0),
    ("CPU load", "CPU:BUSY", 82, 1),
    ("CPU temp.", "CPU:TEMP", 90, 1),
    ("Free memory", "MEM:AVAILABLE_PCT", 110, 1),
    ("Free storage", "FS:ROOT:FREE_PCT", 108, 1),
    ("Link", "NET:LINK", 75, ("Down", "Up", True)),
    ("Undervoltage", "PI:UNDERVOLTAGE", 113, ("Clear", "Active", False)),
    ("Since boot", "PI:UNDERVOLTAGE_OCCURRED", 93, ("Clear", "Occurred", False)),
)


def state_readback(root, name, pv, x, y, width, labels):
    off, on, healthy_on = labels
    node = widget(root, "led", name, x, y, width, 27)
    prop(node, "pv_name", pv)
    prop(node, "tooltip", "$(pv_name)\n$(pv_value)")
    prop(node, "square", True)
    prop(node, "labels_from_pv", False)
    prop(node, "off_label", off)
    prop(node, "on_label", on)
    color(node, "off_color", RED if healthy_on else GREEN)
    color(node, "on_color", GREEN if healthy_on else RED)
    color(node, "foreground_color", WHITE)
    font(node, 11, True)


def diagnostics_panel(hosts):
    margin, host_width, chamber_width = 24, 136, 86
    table_width = host_width + chamber_width + sum(column[2] for column in COLUMNS)
    first_row, row_height = 102, 47
    root = display("PowerPi diagnostics", table_width + 2 * margin,
                   first_row + row_height * len(hosts) + margin)
    label(root, "Title", "POWERPI  /  DIAGNOSTICS", margin, 18, table_width, 36, 26, True)
    label(root, "Host heading", "Host", margin + 10, 70, host_width - 10,
          size=13, bold=True, foreground=MUTED)
    label(root, "Chamber heading", "Chamber", margin + host_width, 70, chamber_width,
          size=13, bold=True, centered=True, foreground=MUTED)
    x = margin + host_width + chamber_width
    for caption, _, width, _ in COLUMNS:
        label(root, f"{caption} heading", caption, x, 70, width, size=13,
              bold=True, centered=True, foreground=MUTED)
        x += width

    for index, (hostname, chamber) in enumerate(hosts):
        device = hostname.upper()
        prefix = f"jackie://SFRS:{chamber}:{device}:DIAG:"
        y = first_row + index * row_height
        card_background(root, f"{device} row", margin, y, row_height - 6, table_width)
        label(root, f"{device} hostname", device, margin + 10, y + 7, host_width - 10,
              size=14, bold=True)
        label(root, f"{device} chamber", chamber, margin + host_width, y + 7, chamber_width,
              size=13, centered=True, foreground=MUTED)
        x = margin + host_width + chamber_width
        for caption, suffix, width, value_format in COLUMNS:
            name, pv = f"{device} {caption}", f"{prefix}{suffix}"
            if isinstance(value_format, tuple):
                state_readback(root, name, pv, x + 7, y + 7, width - 14, value_format)
            else:
                node = numeric_readback(root, name, pv, x + 7, y + 7, width - 14,
                                        27, precision=value_format, font_size=13)
                prop(node, "tooltip", "$(pv_name)\n$(pv_value)")
            x += width
    return root


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("hosts", type=Path, help="Path to powerpi/hosts.conf in sfrs-scifi-lv-ioc")
    args = parser.parse_args()
    hosts = [line.partition("#")[0].split() for line in args.hosts.read_text().splitlines()]
    save(diagnostics_panel([row for row in hosts if row]), DISPLAY)


if __name__ == "__main__":
    main()
