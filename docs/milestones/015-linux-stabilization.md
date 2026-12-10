# Milestone 015 — Linux stabilization continuation

December 10, 2026. Status **Partial**. The earlier [audit](015-linux-stabilization-audit.md)
and its frozen patch retain the pre-implementation findings.

This report describes the earlier implementation. Current endpoint recovery
is covered by [Decision 43](../DESIGN_DECISIONS.md#43-local-api-permissions--approved-for-alpha-1-current-user-reads-broader-policy-pending)
and the [legacy socket correction](015-legacy-socket-recovery.md).

## 1. Milestone Summary

The systemd user service, safe endpoint recovery, native package hooks,
Aqua Computer telemetry correction and optional Conky client are implemented.
The daemon independence checks passed with a disposable user unit on Arrakis.
Production package installation and subsequent login or reboot still need
end-to-end qualification. The P0 release gate remains open.

## 2. Implementation Details

- `packaging/linux/siliconwatch.service` starts as a non-root systemd user
  service, reads through the existing acquisition pipeline and uses the
  manager's default target, journald, a two-second failure restart delay and
  a 15-second stop budget. Timing overrides are persistent user drop-ins.
- `packaging/linux/service-lifecycle` and native package hooks enroll the
  installing user on fresh sudo installs and start their service when a manager
  is reachable. Upgrades reload reachable managers and try to restart only a
  running service. Removal stops services and unregisters enabled units for
  reachable managers. An unattended root installation or migration from a
  version without a unit may need per-user enrollment. No lingering is enabled.
- `src/local_api/os.rs` serializes compatible endpoint owners with a runtime
  directory inode lock. The managed service can recover an empty private
  namespace or an owned socket that refuses a nonblocking connection. Live
  sockets, unexpected entries and unsafe namespaces are left in place.
- `src/hwmon.rs` applies Aqua Computer hwmon driver channel semantics. High
  Flow NEXT converts decilitres per hour to litres per hour and hundredths of a
  percent to percent. Conductivity is nS/cm, genuine fan and pump channels
  retain RPM, and coolant temperature remains °C from millidegrees. Raw integer
  readings are retained. The cache, CLI, GUI, API and Conky use the same
  canonical reading. A corrected measurement has a new identity, so old RPM
  selectors do not silently retarget. No historical recording migration was
  attempted. [Linux hwmon ABI](https://www.kernel.org/doc/html/next/hwmon/aquacomputer_d5next.html)
- `integrations/conky/` ships a native `texeci` example and a bounded Python
  client for API v1. One request supplies all selected IDs per refresh, with
  stale/unavailable presentation and normal refresh-based reconnection.
- The supplied transparent PNG and local fixes for issues #13, #14 and #15
  are preserved. No Rust dependencies were added. Package hooks use systemd
  and util-linux. Python 3 and Conky are needed only for the optional panel.

## 3. Verification Results

| Check | Result |
| --- | --- |
| Rust 1.85 formatting and Clippy, all workspace targets and features | Passed |
| Locked Rust workspace on the host | 290 passed, 0 failed, 2 private-bus tray tests ignored by default |
| Explicit private D-Bus tray tests | 2 passed, 0 failed |
| Strict live Bubblewrap regression suite | 8 passed, 0 failed or skipped |
| Package verification and mocked hook tests | 8 passed, 0 failed |
| Conky stale/unavailable/identity rendering fixture | 1 passed |
| Real Arrakis user manager, X11 and nested native Wayland GUI | Disposably enabled the packaged unit with a test binary/fixture override. Closing the PTY, closing the Sensors window, and triggering **Quit SiliconWatch** through the real tray D-Bus menu each kept the same daemon process and API instance acquiring new readings. |
| Service failure and control | Forced SIGKILL caused systemd to restart the daemon and reclaim the abandoned socket. Explicit stop cleaned the socket. Start, restart, status and journal checks succeeded. Effective timing values survived restart. |
| Conky against the test service | Passed on the Arrakis X11 desktop with 1.25.2 and nested headless Sway with 1.27.1. Displayed fixture readings, reported service outage, reconnected and remained independent of acquisition. Conky 1.25.2 hit its upstream font assertion on Wayland. |
| Native package artifacts | Built and inspected debug fixture archives in Arch, Debian and RPM formats on Arrakis. Verified the unit, package hooks and Conky files. These are fixture archives and carry no release qualification. |
| Package lifecycle acceptance | Clean distribution installs with automatic activation, Alpha 1/2 upgrades, reboot/login/logout, uninstall/reinstall and multi-user isolation were not exercised end to end. |
| Independent AI code review | Pending. Chris approved controls SHA `4790e4eb125c3dc7f2ed1c44c6c08c86fe98f536`. Arrakis lacks the administrator-managed empty MCP policy required for the native review workflow. No reviewer receipt or findings exist. |

## 4. Hardware Validation

Arrakis is CachyOS on Linux 7.3.8-1-cachyos with an Intel Core i9-14900K.
The candidate read 43 hwmon rows. High Flow NEXT reported 0 L/h with raw 0,
100% quality from raw 10000, 334 nS/cm conductivity and 28.71 °C coolant.
The external temperature and dissipated power channels remained unavailable.
NVML initialization still reported status 9. RTX 4080, Corsair iCUE LINK,
Sabine and physical light/dark tray icon rendering remain unverified in this
continuation. The systemd scenarios used synthetic sensors. No hardware
settings were modified.

## 5. Architecture and Design Review

The login-scoped Alpha decision is recorded under Decision 1. Decision 43's
private same-UID socket and read-only protocol are retained. A GUI, tray or
panel neither owns the service process nor creates an acquisition pipeline.
The systemd service owns lifecycle. A user drop-in owns service timing
overrides. The GUI still exposes effective timing and its separate API timeout.

## 6. Known Issues and Risks

- The package enrollment path requires an identified installing account.
  Upgrading from a foreground-only release needs one explicit enrollment step.
  Offline per-user configuration remains user-owned.
- Milestone 014 was absent from public refs, the local branch and reflog,
  retained documentation and available Codex chat summaries searched. Its
  recorder guarantees could not be regressed without the source. No recorder
  was recreated.
- The public website responds at `https://siliconwatch.cgillett.com/`. The
  live page still says public Alpha downloads are forthcoming and that there
  is no service installer. When the editable export is available, preserve
  its dark-mode default and update its install, service and download sections
  in step with a qualified release. Repository installation, API, sensor and
  Conky docs were updated.
- The user-unit fixture tests cover running-session independence. A new login
  after actual package installation or reboot must still be qualified for P0.

## 7. Git Status

Branch `codex/linux-stabilization` is based on
`5f575df09b191f2d217f3a31e3275238510058dd`. All work is local and unstaged.
The original audit patch was preserved. No contribution commit, push, pull
request, issue closure, release or deployment was made.

## 8. Recommended Next Milestone

Finish **015 package and login qualification** first. On disposable systemd
systems, run clean installs, Alpha 1/2 upgrades with an enabled and explicitly
disabled service, reinstall/removal, logout/login and reboot. Verify that each
eligible user starts independently, drop-ins persist, and removal leaves no
running package service. Complete the native independent review on a configured
host and resolve its findings before release.

Queue the **persistent monitoring workspace and multiple visualization types**
milestone after daemon stabilization. Start with the shared-history contract,
selection and compatibility rules, and a line-graph vertical slice. Evaluate
Slint-compatible plotting libraries before selecting a renderer. Render from
one bounded daemon history feed, keep sample retention independent of chart type,
and measure CPU and memory with multiple active windows. Persist chart and window
configurations, restore sizes and monitor assignments, and restore positions
where the compositor permits. Test light and dark themes, compatible multi-sensor
selection, display configuration and reconnect behavior without starting or
stopping the daemon.

1. Phase 1 adds line, area and bar graphs, radial or linear gauges, and digital
   readouts with sparklines. Support titles, colors, thresholds, scaling,
   ranges and visualization-specific settings without dropping history on a switch.
2. Phase 2 adds heatmaps, donut charts and stacked area graphs. Restrict
   parts-of-whole and stacked displays to compatible additive quantities.
3. Phase 3 adds histograms, scatter plots and sensor correlation. Define
   timestamp alignment, missing data and aggregation behavior before making
   comparisons.

Visualization work has not started.

## HANDOFF TO CHATGPT

Chris approved a login-scoped systemd user service for the current Alpha.
The service is implemented with a private same-UID API, journald diagnostics,
persistent timing drop-ins and automatic crash recovery. The daemon owns
acquisition independently of the CLI, GUI, tray and optional Conky panel.
Package hooks enroll the installing account on a fresh sudo install, start
it when its user manager is reachable, try to restart running services on
upgrade and stop reachable services on removal. Upgrades preserve a service
that was explicitly disabled. Foreground-only release upgrades may require
one enrollment step.

The P0 independence tests passed on Arrakis using a disposable unit in the
real user manager. Closing a controlling PTY, closing the native Sensors
window and choosing Quit through the tray D-Bus menu each left the same
daemon and API instance acquiring new readings. SIGKILL triggered systemd
restart and safe abandoned-socket recovery. Stop, start, restart, journal
access and effective timing verification also passed. The GUI was checked
on desktop X11 and nested Wayland. Conky displayed cached readings, reported
an outage, reconnected and left acquisition running after exit. On Wayland
the distro's Conky 1.25.2 hit an upstream font assertion. The verified
Conky 1.27.1 artifact passed the nested test.

Rust 1.85 formatting and Clippy passed, along with 290 workspace tests, two
explicit private-bus tray tests, eight strict Bubblewrap tests, eight
packaging tests and one Conky rendering test. Host-built Arch, Debian and RPM
fixture archives contained their service files and hooks. Clean production
installs, automatic activation through a fresh login or reboot, Alpha 1/2
upgrade transactions, uninstall/reinstall and multi-user behavior remain
unverified. Milestone 015 is Partial and release readiness is withheld.

The High Flow NEXT now uses L/h, percent and nS/cm for the previously
mislabeled rows. Real Arrakis readings were 0 L/h, 100% and 334 nS/cm, with
28.71 °C coolant. The corrected rows have new measurement identities. GPU
driver communication remains unavailable, and Sabine and Corsair were
unverified. Milestone 014's recorder and editable website sources could not
be located. The transparent icon and fixes for #13–#15 remain local and those
issues were left open.

Chris approved review controls at `4790e4eb125c3dc7f2ed1c44c6c08c86fe98f536`.
The independent review still needs a host with the required admin MCP policy.
Work is unstaged on `codex/linux-stabilization`, based on
`5f575df09b191f2d217f3a31e3275238510058dd`, with no commit, push, PR, release
or deployment. Finish package/login qualification and independent review.
Then start the approved visualization plan with a bounded shared-history
framework and restorable line-graph workspace before adding more chart types.
