"""Unit tests for Linux AC and battery sysfs reporting."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import agent


def _write(path: Path, value: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value, encoding="utf-8")


def _supply(root: Path, name: str, **fields: str) -> Path:
    supply = root / name
    supply.mkdir(parents=True, exist_ok=True)
    for key, value in fields.items():
        _write(supply / key, value)
    return supply


class PowerSysfsTests(unittest.TestCase):
    def test_plugged_in_charging(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _supply(root, "ADP1", type="Mains\n", online="1\n")
            _supply(
                root,
                "BAT1",
                type="Battery\n",
                present="1\n",
                status="Charging\n",
                capacity="6\n",
                power_now="22900000\n",
            )
            self.assertEqual(
                agent._power(root),
                {
                    "ac_online": True,
                    "battery_percent": 6,
                    "battery_status": "Charging",
                    "battery_power_w": 22.9,
                },
            )

    def test_on_battery_discharging(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _supply(root, "AC", type="Mains\n", online="0\n")
            _supply(
                root,
                "BAT0",
                type="Battery\n",
                present="1\n",
                status="Discharging\n",
                capacity="41\n",
                power_now="12500000\n",
            )
            self.assertEqual(
                agent._power(root),
                {
                    "ac_online": False,
                    "battery_percent": 41,
                    "battery_status": "Discharging",
                    "battery_power_w": 12.5,
                },
            )

    def test_no_power_supply_hosts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(agent._power(root), {})
            missing = root / "missing"
            self.assertEqual(agent._power(missing), {})
            _supply(root, "hid-keyboard", type="USB\n")
            self.assertEqual(agent._power(root), {})

    def test_absent_battery_and_partial_reads(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _supply(root, "ADP1", type="Mains\n", online="1\n")
            _supply(root, "BAT0", type="Battery\n", present="0\n", capacity="99\n")
            _supply(root, "BAT1", type="Battery\n", present="1\n", status="Full\n")
            self.assertEqual(
                agent._power(root),
                {"ac_online": True, "battery_status": "Full"},
            )

    def test_unreadable_files_do_not_raise(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _supply(root, "ADP1", type="Mains\n")
            _supply(
                root,
                "BAT1",
                type="Battery\n",
                present="1\n",
                status="Unknown\n",
                capacity="not-a-number\n",
                power_now="nope\n",
            )
            self.assertEqual(
                agent._power(root),
                {"ac_online": False, "battery_status": "Unknown"},
            )

    def test_snapshot_includes_power_only_when_present(self) -> None:
        cfg = {"device_id": "surfaced", "device_name": "Surface"}
        charging = {
            "ac_online": True,
            "battery_percent": 6,
            "battery_status": "Charging",
            "battery_power_w": 22.9,
        }
        with patch.object(agent, "_power", return_value=charging):
            snap = agent.snapshot(cfg)
        self.assertEqual(snap["power"], charging)

        with patch.object(agent, "_power", return_value={}):
            snap = agent.snapshot(cfg)
        self.assertNotIn("power", snap)


if __name__ == "__main__":
    unittest.main()
