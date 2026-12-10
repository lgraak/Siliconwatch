# SiliconWatch native Linux packages

The examples use the proposed `v0.1.0-alpha.2` package names. Reviewers should use the packages and `SHA256SUMS` from the same candidate. Once a release is approved and published, obtain both from that version's GitHub release.

## Install

Run the package manager from the directory containing the downloaded candidate.
The Debian package is built on Debian 12. Ubuntu 24.04 is a separate installation
target. Test the installed distribution and version before relying on compatibility with Linux Mint, CachyOS or EndeavourOS.

```sh
# Debian 12 or Ubuntu 24.04
sudo apt install ./siliconwatch-0.1.0-alpha.2-linux-amd64.deb

# Fedora 44 candidate; see the report before trying other Fedora versions
sudo dnf install ./siliconwatch-0.1.0-alpha.2-linux-x86_64.rpm

# Arch Linux at a compatible rolling snapshot
sudo pacman -U ./siliconwatch-0.1.0-alpha.2-linux-x86_64.pkg.tar.zst
```

The candidates are unsigned. Package-manager trust policy may reject them;
do not disable global signature verification to make installation succeed.
In particular, this build does not establish Fedora 45 installation support.
Derivative compatibility is not implied by a successful base-distribution test.
Verify the package SHA-256 against the associated checksum manifest before installation. For the Debian package, run the following check.

```sh
file=siliconwatch-0.1.0-alpha.2-linux-amd64.deb
awk -v name="$file" '$2 == name' SHA256SUMS | sha256sum --strict --check -
```

Back up your configuration before upgrading. If upgrading an older release
that used a foreground daemon, stop that old process before switching to the
service. Alpha 1 cannot read GUI profiles containing a `[monitoring]` table.

The packages install `siliconwatch.service` into the systemd user unit search
path alongside the CLI, GUI, desktop entry and icon. On a fresh install through
sudo, the package enables the user unit for the installing account and starts
it if that account has a reachable user manager. Subsequent starts of that
user manager load it through `default.target`. An image build, root-only
installation, or upgrade from a version without a user unit can enroll the
intended user by running this once as that user.

```sh
systemctl --user enable --now siliconwatch.service
```

Upgrades reload active user managers and try to restart a running service.
They preserve a stopped service, an explicit disable, and per-user drop-ins.
Upgrades from the published foreground-only Alphas enroll the sudo installing
account. If that account has a valid saved GUI profile with custom daemon
timings, the upgrade saves them in `~/.config/siliconwatch/service-migrated.env`
as persistent service defaults. Explicit timing overrides still take precedence.
The upgrade reads the login manager's `XDG_CONFIG_HOME` when available.
If the user manager is offline and the next login uses a custom
`XDG_CONFIG_HOME`, export that value before installing and preserve it through
sudo with `--preserve-env=XDG_CONFIG_HOME`. The offline enrollment and profile
migration use that location. They otherwise use the standard home directories.
For a GUI-only custom location or
timings supplied only as terminal arguments, use the saved profile or last
command as a reference and create the drop-in below.
Stop any running foreground daemon from its original terminal before upgrading.
The service runs without a terminal and continues collecting while the GUI,
tray, and other telemetry clients are closed. Launch SiliconWatch from the
desktop menu. An unavailable service is shown as disconnected and the client
retries automatically.

An online installation waits for the daemon to establish the local API.
If startup fails, the package manager prints the service diagnostic so you
can inspect the user service journal and correct the startup problem.

## Manage monitoring

```sh
systemctl --user status siliconwatch.service
systemctl --user restart siliconwatch.service
systemctl --user stop siliconwatch.service
systemctl --user start siliconwatch.service
journalctl --user -u siliconwatch.service -b
```

Use `systemctl --user disable --now siliconwatch.service` to stop monitoring
and opt out of login startup. A normal user manager follows the system's login
and logout policy. To explicitly allow your user manager to run before login
and after logout, use `loginctl enable-linger "$USER"` if permitted by system
policy. Reverse it with `loginctl disable-linger "$USER"`. The package does
not change lingering.

To change service timings, run `systemctl --user edit siliconwatch.service`
and save a drop-in such as the one below. Restart the service and check
**Settings → Monitoring** for the effective values.

```ini
[Service]
Environment=SILICONWATCH_INTERVAL_MS=1234 SILICONWATCH_STALE_AFTER_MS=4321
```

The owner-only endpoint is `$XDG_RUNTIME_DIR/siliconwatch/api.sock`. A
service crash triggers a delayed systemd restart. The daemon checks an
abandoned endpoint before recovering it and refuses to take over a listening
or unrecognized endpoint. Legacy foreground releases can leave an abandoned
private socket without an ownership record. The service checks for a live
binding before recovering it. Persistent failures are limited to four starts
within two minutes, with five seconds between retries. Use journald to diagnose
startup errors. After correcting the cause, run
`systemctl --user reset-failed siliconwatch.service` and start the unit. Do not run
the GUI or the daemon as root or relax socket permissions. The read-only API
and optional [Conky example](../../integrations/conky/README.md) are bundled
under `api/` and `conky/` beside this guide.

```sh
siliconwatch sensors
siliconwatch sensors --json
```

These CLI commands perform a direct read. GUI and panel refreshes read the
daemon cache.

## Sensors and settings

The Sensors table groups observations by source and displays Current, Minimum,
Maximum and Average. These statistics cover the GUI session's observed valid
readings, not durable history. Expand a source and select a sensor for Device
Details. Unsupported values and diagnostics remain visible. Temperatures can
be displayed in Celsius or Fahrenheit; RPM, volts and raw values are preserved.

OLED Black is the default appearance. Settings also offers Dark and Light,
font/row/column controls and window geometry. **Minimize to Tray** defaults off:
closing the last window quits. Enable it only with a working desktop
StatusNotifierItem tray host. With a usable host, closing Sensors hides it and
the tray offers Open Sensors, Settings, Reconnect and Quit SiliconWatch. With no
usable host, the last-window close exits; losing the host while hidden restores
Sensors. Desktop focus and tray presentation remain compositor dependent.
Do not install desktop extensions solely to meet this candidate's expectations.

Under **Settings → Import, Export & Recovery**, enter a complete absolute local
file path, choose **Export Settings…** or **Import Settings…**, review the
confirmation/preview and confirm. Imports replace a complete validated profile.
Leave device-group preferences out of exports unless you intend to include
source identity selectors. Imported group matches require explicit review
against the current inventory. See `GUI.md` for profile/recovery details.

Preferences live at `$XDG_CONFIG_HOME/siliconwatch/config.toml`, or
`~/.config/siliconwatch/config.toml` when `XDG_CONFIG_HOME` is unset. The GUI
creates private preferences and retains a prior valid profile as
`config.toml.bak`. Package installation and removal do not own these files.

**Settings → Monitoring** shows both your requested daemon timings and the current daemon's effective timings. The GUI stores requested timings for reference. Use the systemd drop-in above to apply those values to the installed daemon. The GUI’s saved API response timeout applies to its next requests.

## Missing sensors or a failed GUI launch

Linux hwmon devices can expose temperatures, voltages and fan or pump RPM.
The Aqua Computer High Flow NEXT reports coolant flow in L/h, water quality
in percent, conductivity in nS/cm and coolant temperature in °C. The first
three channels use different measurement identities than the old RPM rows.
Select the new IDs in any saved external panel configuration. The optional NVIDIA NVML provider can supply GPU temperature, utilization, memory, clocks, performance state and supported fan or power readings. A missing motherboard sensor is not evidence
that the GUI needs elevated permissions. Review `siliconwatch sensors --json`
and the GUI diagnostics. Follow the distribution's ordinary supported-driver
documentation; do not force monitoring drivers, bypass ACPI protections, change
PWM controls or load an untrusted module for this test. No hardware controls are
provided by SiliconWatch.

A graphical login session, fonts and a working OpenGL/EGL stack are required.
The package declares Winit/FemtoVG runtime libraries, but a suitable Mesa or
vendor driver remains part of the desktop environment. Wayland or X11 display
access must be available to the current user. Starting the GUI over a headless
shell does not establish GUI compatibility. An absent DBus/tray host does not
authorize background daemon management. Consult the verification report for
tested backends, software rendering and unexecuted desktop/accessibility checks.

## Remove

Quit the GUI. To remove per-user login enrollment for this account and stop
its service before uninstalling, run:

```sh
systemctl --user disable --now siliconwatch.service
```

The package removal hook stops active package services in reachable user
managers. Stop any manually launched daemon separately. Configuration,
including per-user drop-ins and GUI preferences, is retained.

```sh
sudo apt remove siliconwatch       # Debian family
sudo dnf remove siliconwatch       # Fedora
sudo pacman -R siliconwatch        # Arch family
```

Preferences and exported profiles remain. To remove preferences intentionally,
quit all SiliconWatch GUI instances, locate the exact configuration directory
described above and delete its `config.toml` and `config.toml.bak` files using
your file manager. Preserve exported profiles you still need. Do not remove
unrelated configuration or runtime directories.
