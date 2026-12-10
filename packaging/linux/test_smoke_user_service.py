"""Check Conky smoke output windows independently of the compositor."""

import importlib.util
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location(
    "smoke_user_service", Path(__file__).with_name("smoke-user-service.py")
)
smoke = importlib.util.module_from_spec(spec)
spec.loader.exec_module(smoke)


class ReconnectOutput(unittest.TestCase):
    def test_initial_outage_and_value_do_not_satisfy_later_windows(self):
        unavailable = "SiliconWatch: daemon unavailable"
        value = "Fixture coolant: 45 °C (last refresh: age bound 0.25s, limit 4.32s)"
        with tempfile.TemporaryFile() as output:
            def append(text):
                output.write(text.encode())
                output.flush()

            append(f"{unavailable}\n{value}\n")
            stop = output.tell()
            self.assertEqual(smoke.conky_output_since(output.fileno(), stop), [])
            append(f"{unavailable}\n")
            self.assertEqual(smoke.conky_output_since(output.fileno(), stop), [unavailable])
            start = output.tell()
            append(value)
            self.assertEqual(smoke.conky_output_since(output.fileno(), start), [])
            append("\n")
            self.assertTrue(smoke.CONKY_VALUE.fullmatch(
                smoke.conky_output_since(output.fileno(), start)[0]
            ))
