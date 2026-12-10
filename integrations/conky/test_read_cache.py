"""Regression checks for the Conky client presentation contract."""

import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("read_cache", Path(__file__).with_name("read-cache.py"))
cache = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cache)


class Rendering(unittest.TestCase):
    def test_panel_reports_output_beyond_buffer_budget(self):
        sensor = {"identity": {"candidate": "flow"}, "value": 1, "unit": "A" * 1024, "status": "ok"}
        observation = {"freshness": {"state": "within_budget", "upper_ns": "100"},
                       "snapshot": {"sensors": [sensor]}}
        result = {"service_current": True, "observation": observation, "stale_after_ns": "3000000000"}
        selected = {f"Row {i}": "flow" for i in range(cache.MAX_ROWS)}
        self.assertEqual(cache.render(result, selected), "SiliconWatch: panel output exceeds 64 KiB")

    def test_current_stale_unavailable_and_expired_identity(self):
        sensor = {"identity": {"candidate": "flow"}, "value": 0, "unit": "L/h", "status": "ok"}
        observation = {"freshness": {"state": "within_budget", "upper_ns": "2500000000"},
                       "snapshot": {"sensors": [sensor]}}
        result = {"service_current": True, "observation": observation, "stale_after_ns": "3000000000"}
        selected = {"Coolant": "flow"}
        self.assertEqual(cache.render(result, selected),
                         "Coolant: 0 L/h (last refresh: age bound 2.50s, limit 3.00s)")

        result["service_current"] = False
        observation["freshness"]["state"] = "stale"
        self.assertEqual(cache.render(result, selected), "Coolant: stale")
        observation["freshness"]["state"] = "within_budget"
        self.assertEqual(cache.render(result, selected), "Coolant: unavailable")

        result["service_current"] = True
        sensor.update(status="permission_denied", value=None)
        self.assertEqual(cache.render(result, selected), "Coolant: permission denied")
        self.assertEqual(cache.render(result, {"Coolant": "old-rpm-id"}), "Coolant: unavailable")
        observation["snapshot"]["sensors"].append(sensor)
        self.assertEqual(cache.render(result, selected), "Coolant: unavailable")

    def test_config_is_bounded_and_regular(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "panel.json"
            path.write_text('{"Coolant":"flow"}')
            self.assertEqual(cache.read_config(path), {"Coolant": "flow"})
            path.write_bytes(b" " * (cache.MAX_CONFIG + 1))
            with self.assertRaises(ValueError):
                cache.read_config(path)
            path.write_text(json.dumps({str(i): "flow" for i in range(cache.MAX_ROWS + 1)}))
            with self.assertRaises(ValueError):
                cache.read_config(path)
            path.unlink()
            os.mkfifo(path)
            with self.assertRaises(ValueError):
                cache.read_config(path)
