"""Check package-hook service operations without altering a user manager."""

import os
from pathlib import Path
import subprocess
import tempfile
import unittest

HOOK = Path(__file__).with_name("service-lifecycle")


class Lifecycle(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        scripts = {
            "id": "printf '1000\n'",
            "loginctl": """
case "$*" in
    list-users*) printf '0 root\n1000 alice\n1001 bob\n' ;;
    "show-user alice "*) printf '%s\n' "$FAKE_RUNTIME" ;;
    *) exit 1 ;;
esac
""",
            "runuser": '''printf "runuser %s\n" "$*" >> "$CALL_LOG"
case "$*" in
    *"enable --now siliconwatch.service") [ "${FAIL_START:-0}" != 1 ] ;;
esac''',
        }
        for name, script in scripts.items():
            path = self.root / name
            path.write_text("#!/bin/sh\n" + script + "\n")
            path.chmod(0o755)

    def calls(self, action, online=True):
        log = self.root / "calls"
        env = dict(os.environ, PATH=f"{self.root}:{os.defpath}", CALL_LOG=str(log), FAKE_RUNTIME=str(self.root) if online else "",
                   SUDO_USER="alice", SUDO_UID="1000")
        subprocess.run(["/bin/sh", HOOK, action], env=env, check=True)
        return log.read_text().splitlines()

    def user_call(self, operation):
        return (f"runuser -u alice -- env XDG_RUNTIME_DIR={self.root} "
                f"DBUS_SESSION_BUS_ADDRESS=unix:path={self.root}/bus systemctl --user {operation} siliconwatch.service")

    def test_first_install_enrolls_installing_account(self):
        calls = self.calls("install")
        self.assertIn(self.user_call("enable --now"), calls)
        self.assertFalse(any("root@.host" in row or "-u bob" in row for row in calls))

    def test_first_install_without_a_manager_uses_offline_enable(self):
        self.assertIn("runuser -u alice -- env -u XDG_RUNTIME_DIR "
                      "-u DBUS_SESSION_BUS_ADDRESS systemctl --user --root=/ enable siliconwatch.service",
                      self.calls("install", online=False))

    def test_online_start_failure_reports_status_without_offline_enable(self):
        log = self.root / "failures"
        env = dict(os.environ, PATH=f"{self.root}:{os.defpath}", CALL_LOG=str(log),
                   FAKE_RUNTIME=str(self.root), SUDO_USER="alice", SUDO_UID="1000", FAIL_START="1")
        result = subprocess.run(["/bin/sh", HOOK, "install"], env=env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn("could not start", result.stderr)
        calls = log.read_text().splitlines()
        self.assertIn(self.user_call("status --no-pager"), calls)
        self.assertFalse(any("--root=/" in row for row in calls))

    def test_upgrade_tries_restart_without_enabling(self):
        calls = self.calls("upgrade")
        self.assertIn(self.user_call("try-restart"), calls)
        self.assertFalse(any(" enable " in row or " start " in row for row in calls))

    def test_legacy_upgrade_migrates_before_enrollment(self):
        calls = self.calls("legacy-upgrade")
        migrate = (f"runuser -u alice -- env XDG_RUNTIME_DIR={self.root} "
                   f"DBUS_SESSION_BUS_ADDRESS=unix:path={self.root}/bus "
                   "/usr/lib/siliconwatch/service-lifecycle migrate-timing")
        self.assertLess(calls.index(migrate), calls.index(self.user_call("enable --now")))

    def test_offline_legacy_upgrade_migrates_before_offline_enable(self):
        calls = self.calls("legacy-upgrade", online=False)
        migrate = ("runuser -u alice -- env XDG_RUNTIME_DIR= "
                   "DBUS_SESSION_BUS_ADDRESS=unix:path=/bus "
                   "/usr/lib/siliconwatch/service-lifecycle migrate-timing")
        enroll = ("runuser -u alice -- env -u XDG_RUNTIME_DIR "
                  "-u DBUS_SESSION_BUS_ADDRESS systemctl --user --root=/ enable siliconwatch.service")
        self.assertLess(calls.index(migrate), calls.index(enroll))

    def test_removal_stops_and_unregisters_active_usable_manager(self):
        calls = self.calls("remove")
        self.assertIn(self.user_call("stop"), calls)
        self.assertIn(self.user_call("disable"), calls)
        self.assertFalse(any("-u bob" in row for row in calls))
