#!/usr/bin/env python3
"""Exercise a disposable copy of the packaged unit on a logged-in desktop."""

import argparse
import json
import os
from pathlib import Path
import pty
import re
import secrets
import select
import socket
import subprocess
import tempfile
import time

HERE = Path(__file__).resolve().parent
CONKY_VALUE = re.compile(
    r"Fixture coolant: 45 °C \(last refresh: age bound \d+\.\d{2}s, limit \d+\.\d{2}s\)"
)
CONKY_LAST = re.compile(
    r"Panel row 11: 56 °C \(last refresh: age bound \d+\.\d{2}s, limit \d+\.\d{2}s\)"
)


def conky_output_since(fd, offset):
    data = os.pread(fd, 1024 * 1024, offset)
    if offset and os.pread(fd, 1, offset - 1) != b"\n":
        data = data.partition(b"\n")[2]
    return [line.decode() for line in data.split(b"\n")[:-1]]


def wait_for(action, timeout=15):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            value = action()
            if value:
                return value
        except (FileNotFoundError, ConnectionError, TimeoutError, KeyError):
            pass
        time.sleep(0.05)
    raise AssertionError("Condition did not become true before deadline")


def request(runtime, method):
    with socket.socket(socket.AF_UNIX) as stream:
        stream.settimeout(1)
        stream.connect(str(runtime / "siliconwatch/api.sock"))
        stream.sendall((json.dumps({"api_version": 1, "method": method}) + "\n").encode())
        with stream.makefile() as reading:
            return json.loads(reading.readline())


def cached(runtime):
    result = request(runtime, "get_snapshot")
    return result, result["result"]["observation"]


def close_terminal(command):
    pid, master = pty.fork()
    if pid == 0:
        os.execl("/bin/sh", "sh", "-c", 'systemctl --user status "$1" --no-pager; '
                 'printf "\\nTERMINAL-READY\\n"; exec sleep 60', "sh", command)
    observed = b""
    try:
        deadline = time.monotonic() + 10
        while b"TERMINAL-READY" not in observed:
            remaining = deadline - time.monotonic()
            assert remaining > 0 and select.select([master], [], [], remaining)[0]
            observed += os.read(master, 4096)
        assert b"active (running)" in observed
    finally:
        os.close(master)
        os.waitpid(pid, 0)


def tray_quit(binary, env):
    with subprocess.Popen([binary], env=env, stdin=subprocess.DEVNULL) as gui:
        try:
            def menu_name():
                assert gui.poll() is None, "GUI exited before its tray menu became available"
                listing = subprocess.check_output(["busctl", "--user", "--unique", "--no-pager",
                                                   "--no-legend", "list"], text=True)
                for row in listing.splitlines():
                    name, pid, *_ = row.split()
                    if pid != str(gui.pid):
                        continue
                    prop = subprocess.run(["busctl", "--user", "get-property", name,
                                           "/StatusNotifierItem", "org.kde.StatusNotifierItem", "Id"],
                                          text=True, capture_output=True)
                    if prop.returncode == 0 and prop.stdout.strip() == 's "siliconwatch"':
                        return name
                return None
            name = wait_for(menu_name)
            subprocess.run(["busctl", "--user", "call", name, "/MenuBar", "com.canonical.dbusmenu",
                            "Event", "isvu", "4", "clicked", "s", "", "0"], check=True)
            assert gui.wait(timeout=10) == 0
        finally:
            if gui.poll() is None:
                gui.terminate()
                gui.wait(timeout=5)


def conky_test(binary, fixture, evidence, env, selected, stop, start):
    integration = HERE.parent.parent / "integrations/conky"
    config = fixture / "panel.json"
    config.write_text(json.dumps(selected))
    source = (integration / "conky.conf").read_text().replace("own_window = true,",
                                                              "own_window = true, out_to_console = true,")
    if env.get("WAYLAND_DISPLAY") and not env.get("DISPLAY"):
        source = source.replace("own_window = true,", "own_window = true, out_to_x = false, out_to_wayland = true,")
    source = source.replace("/usr/share/doc/siliconwatch/conky/read-cache.py",
                            str(integration / "read-cache.py"))
    source = source.replace('"$HOME/.config/siliconwatch/conky.json"', str(config))
    conky_config = fixture / "conky.conf"
    conky_config.write_text(source)
    with (evidence / "conky-stdout.log").open("w+b") as output, \
         (evidence / "conky-stderr.log").open("wb") as errors:
        with subprocess.Popen(["stdbuf", "-oL", binary, "-c", conky_config],
                              env=env, stdout=output, stderr=errors) as conky:
            try:
                def observed(predicate, offset=0):
                    assert conky.poll() is None, "Conky exited unexpectedly"
                    return any(predicate(line) for line in conky_output_since(output.fileno(), offset))
                wait_for(lambda: observed(CONKY_VALUE.fullmatch))
                wait_for(lambda: observed(CONKY_LAST.fullmatch))
                stop_offset = os.fstat(output.fileno()).st_size
                stop()
                wait_for(lambda: observed(lambda line: line == "SiliconWatch: daemon unavailable",
                                          stop_offset))
                start_offset = os.fstat(output.fileno()).st_size
                start()
                wait_for(lambda: observed(CONKY_VALUE.fullmatch, start_offset))
                wait_for(lambda: observed(CONKY_LAST.fullmatch, start_offset))
            finally:
                if conky.poll() is None:
                    conky.terminate()
                    conky.wait(timeout=5)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--daemon", type=Path, required=True)
    parser.add_argument("--conky", type=Path)
    parser.add_argument("--gui", type=Path, required=True)
    parser.add_argument("--native-check", type=Path, required=True)
    parser.add_argument("--evidence", type=Path, required=True)
    args = parser.parse_args()
    evidence = args.evidence.resolve()
    evidence.mkdir(parents=True, exist_ok=True)
    manager_runtime = Path(os.environ["XDG_RUNTIME_DIR"])
    units = manager_runtime / "systemd/user"
    units.mkdir(parents=True, exist_ok=True)
    unit = f"siliconwatch-smoke-{secrets.token_hex(5)}.service"
    destination = units / unit

    def ctl(*arguments, check=True):
        return subprocess.run(["systemctl", "--user", *arguments], check=check,
                              text=True, stdout=subprocess.PIPE).stdout

    with tempfile.TemporaryDirectory(prefix="sw-test-", dir=manager_runtime) as location:
        fixture = Path(location)
        runtime = fixture / "run"
        runtime.mkdir(mode=0o700)
        hwmon = fixture / "hwmon"
        hwmon.mkdir()
        device = fixture / "fixture-device"
        sensor = device / "hwmon/hwmon0/temp1_input"
        sensor.parent.mkdir(parents=True)
        sensor.with_name("device").symlink_to(device)
        (hwmon / "hwmon0").symlink_to(sensor.parent)
        sensor.with_name("name").write_text("fixture\n")
        sensor.write_text("42000\n")
        source = (HERE / "siliconwatch.service").read_text()
        source = source.replace("/usr/bin/siliconwatch daemon",
                                f'"{args.daemon.resolve()}" daemon --hwmon-root "{hwmon}"')
        source = source.replace("[Service]\n", f'[Service]\nEnvironment="XDG_RUNTIME_DIR={runtime}" '
                                'SILICONWATCH_INTERVAL_MS=1234 SILICONWATCH_STALE_AFTER_MS=4321\n')
        source = source.replace("EnvironmentFile=-%h/.config/siliconwatch/service-migrated.env\n", "")
        destination.write_text(source)
        try:
            ctl("daemon-reload")
            rejected_directory = runtime / "siliconwatch"
            rejected_directory.mkdir(mode=0o700)
            unknown = rejected_directory / "unrecognized"
            unknown.write_text("preserve\n")
            failure = subprocess.run(["systemctl", "--user", "start", unit],
                                     capture_output=True, text=True, timeout=20)
            assert failure.returncode != 0
            assert unknown.read_text() == "preserve\n"
            journal = subprocess.check_output(["journalctl", "--user", "-u", unit, "-b", "--no-pager"],
                                              text=True)
            assert "local API endpoint is occupied" in journal
            wait_for(
                lambda: ctl("show", "-p", "Result", "--value", unit).strip() == "start-limit-hit",
                timeout=35,
            )
            assert ctl("show", "-p", "NRestarts", "--value", unit).strip() == "4"
            ctl("reset-failed", unit)
            unknown.unlink()
            with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as legacy:
                endpoint = rejected_directory / "api.sock"
                legacy.bind(str(endpoint))
                endpoint.chmod(0o600)
            assert set(rejected_directory.iterdir()) == {endpoint}
            print("PASS systemd start fails before API readiness for an unrecognized endpoint", flush=True)
            print("PASS systemd caps repeated startup failures", flush=True)
            ctl("enable", "--runtime", "--now", unit)
            assert (rejected_directory / "api.owner").is_file()
            print("PASS systemd automatically recovers a private legacy socket without an ownership record",
                  flush=True)
            assert ctl("is-enabled", unit).strip() == "enabled-runtime"
            assert request(runtime, "get_info")["ok"]
            print("PASS systemd start completes only after the API is listening", flush=True)
            def observe(expected):
                result, observation = cached(runtime)
                if observation and result["result"]["service_current"]:
                    coolant = next(row for row in observation["snapshot"]["sensors"]
                                   if row["attribute"] == "temp1_input")
                    if coolant["value"] == expected:
                        return result["instance_id"]
                return None

            instance = wait_for(lambda: observe(42))
            monitoring = {"schema_version": 1, "interval_ms": 1234, "stale_after_ms": 4321}
            assert request(runtime, "get_info")["result"]["monitoring"] == monitoring
            main_pid = ctl("show", "-p", "MainPID", "--value", unit)

            def unchanged(expected):
                assert wait_for(lambda: observe(expected)) == instance
                assert ctl("show", "-p", "MainPID", "--value", unit) == main_pid

            close_terminal(unit)
            sensor.write_text("43000\n")
            unchanged(43)
            print("PASS closing controlling terminal preserves service and acquisitions", flush=True)

            env = dict(os.environ, XDG_RUNTIME_DIR=str(runtime),
                       XDG_CONFIG_HOME=str(fixture / "gui-config"),
                       SW_NATIVE_OUTPUT=str(evidence / "default-close"),
                       SW_NATIVE_TRAY_SCENARIO="default-close")
            if env.get("WAYLAND_DISPLAY") and not Path(env["WAYLAND_DISPLAY"]).is_absolute():
                env["WAYLAND_DISPLAY"] = str(manager_runtime / env["WAYLAND_DISPLAY"])
            subprocess.run([args.native_check.resolve()], env=env, check=True, timeout=55)
            sensor.write_text("44000\n")
            unchanged(44)
            print("PASS closing the native GUI window preserves service and acquisitions", flush=True)

            tray_quit(args.gui.resolve(), env)
            sensor.write_text("45000\n")
            unchanged(45)
            print("PASS Quit SiliconWatch over the tray D-Bus menu preserves service and acquisitions", flush=True)

            ctl("kill", "--kill-whom=main", "--signal=KILL", unit)
            def recovered():
                current = observe(45)
                return current and current != instance and current
            restarted = wait_for(recovered)
            assert restarted != instance
            print("PASS SIGKILL triggers systemd restart and recovers the abandoned socket", flush=True)
            # Each scenario intentionally starts the unit in quick succession.
            # Test the restart budget separately from the client reconnection cases.
            ctl("reset-failed", unit)
            ctl("restart", unit)
            assert wait_for(lambda: observe(45)) != restarted
            ctl("stop", unit)
            assert not (runtime / "siliconwatch/api.sock").exists()
            ctl("start", unit)
            wait_for(lambda: observe(45))
            assert request(runtime, "get_info")["result"]["monitoring"] == monitoring
            if args.conky:
                for index in range(2, 12):
                    sensor.with_name(f"temp{index}_input").write_text(f"{45 + index}000\n")
                def panel_sensors():
                    _, observation = cached(runtime)
                    rows = observation["snapshot"]["sensors"]
                    return rows if len(rows) == 11 else None
                identities = {row["attribute"]: row["identity"]["candidate"]
                              for row in wait_for(panel_sensors)}
                selected = {"Fixture coolant": identities["temp1_input"]}
                selected.update((f"Panel row {i}", identities[f"temp{i}_input"])
                                for i in range(2, 12))
                assert all(selected.values())
                conky_test(args.conky.resolve(), fixture, evidence, env, selected,
                           lambda: ctl("stop", unit), lambda: ctl("start", unit))
                print("PASS Conky renders the last row of an eleven-sensor panel across reconnect",
                      flush=True)
                instance = wait_for(lambda: observe(45))
                main_pid = ctl("show", "-p", "MainPID", "--value", unit)
                sensor.write_text("46000\n")
                unchanged(46)
                print("PASS Conky displays cache data, reconnects after restart and leaves acquisition running on exit",
                      flush=True)
            print(ctl("status", "--no-pager", unit), flush=True)
            journal = subprocess.run(["journalctl", "--user", "-u", unit, "-b", "--no-pager"],
                                     text=True, capture_output=True, check=True)
            (evidence / "journal.log").write_text(journal.stdout)
        finally:
            ctl("disable", "--runtime", "--now", unit, check=False)
            destination.unlink(missing_ok=True)
            ctl("daemon-reload", check=False)


if __name__ == "__main__":
    main()
