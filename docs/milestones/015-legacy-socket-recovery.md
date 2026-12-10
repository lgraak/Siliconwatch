# Milestone 015 — Legacy socket recovery correction

## 1. Milestone summary

2026-12-10. **Complete.** Implemented automatic recovery for the confirmed
Alpha-era abandoned socket and bounded repeated startup failures. The corrected
Arch candidate is installed on Arrakis. Physical reboot and automatic startup
passed, and Chris confirmed the desktop checks. Earlier
work is recorded in the [production qualification](015-production-qualification.md)
and [independent review](015-independent-review-and-acceptance.md) reports.

## 2. Implementation and cause

The preserved namespace at `/run/user/1000/siliconwatch-legacy` contained only
`api.sock`. Both objects belonged to UID/GID 1000, with modes 0700 and 0600
respectively and mtimes of 06:32:44 PST on December 10. The pathname refused
connections. The installed recovery implementation required an `api.owner`
record, which the foreground-only Alpha never created. An isolated A/B test
reproduced the installed binary's refusal and showed the recovery correction
accepting the same layout. Chris's manual relocation restored service and
provided diagnostic evidence.

The systemd-managed opt-in now accepts a private legacy namespace with one
owned, single-link socket only after nonblocking stream and datagram probes
both return `ECONNREFUSED`. A matching ownership record must pass the same
checks. This catches live bindings before `listen` and across network
namespaces. Directory, ownership-record and socket identity are rechecked.
Managed cleanup removes the verified record first, so interruption leaves
a recoverable markerless socket. An empty private directory is also recoverable.
Invalid ownership records and unexpected entries require inspection. The unit
waits five seconds between restart attempts and allows four starts within
120 seconds.

The transparent PNG supplies the launcher, window and tray artwork. Conky
consumes the local cache and reconnects independently of systemd. GitHub issue
[#13](https://github.com/lgraak/Siliconwatch/issues/13) improves strict mount
fixture diagnostics, [#14](https://github.com/lgraak/Siliconwatch/issues/14)
documents verified review-byte inspection, and
[#15](https://github.com/lgraak/Siliconwatch/issues/15) covers effective timing
metadata with exact API assertions.

Key paths include `src/local_api/os.rs`, `tests/local_api_cli.rs`,
`packaging/linux/siliconwatch.service`, `src/hwmon.rs`, `src/main.rs`,
`gui/src/app.rs`, and `docs/api/local-v1.md`. Aqua Computer's source label
is retained in CLI JSON and the API. The CLI table and GUI show the canonical
measurement and unit. No dependencies were added.

## 3. Verification

- Formatting, Clippy with warnings denied, and the strict workspace suite
  passed. The workspace reported 295 passed, zero failed and two opt-in tray
  tests ignored. The strict flag required the cross-namespace regression to
  execute. Linux packaging unit tests passed 13. The strict Sabine live mount
  suite passed eight against the exact frozen source.
- The socket fixtures preserved live listeners, bound non-listeners, a live
  datagram socket, an abandoned multiply linked socket, a cross-namespace
  endpoint, unknown entries, and invalid ownership records. The tests
  exercised matching and missing ownership records. Two separate injected
  SIGKILLs immediately before socket unlink left a markerless socket and the
  next opted-in invocation served the API. The paths tested were graceful
  shutdown and recovery of an abandoned managed socket.
- The final optimized Arch package passed real clean installation, Alpha 1
  and Alpha 2 upgrades, preferences and timing preservation, preservation
  of a disabled service, uninstall and reinstall, and simultaneous separate
  users with cross-user access denied. The published Alpha 2 daemon was
  killed to produce the private markerless endpoint, then the native package
  upgrade automatically activated monitoring and advanced the sample sequence.
  After rebooting the disposable VM, normal SSH login restored service with
  lingering disabled and the sequence advanced from 1 to 2.
- The final native systemd smoke suite verified readiness, the restart cap,
  preserved unknown files, recovery of the legacy socket, SIGKILL recovery,
  and advancing acquisition through terminal, GUI, tray and Conky closure.
  Conky reconnected and displayed the last row of an eleven-sensor fixture.
  GUI closure and tray quit used a headless Wayland session. Physical tray
  appearance requires a desktop check.
- The Aqua Computer fixture preserved the source label and raw count 1000
  in CLI JSON and the API, alongside canonical 100.0 L/h and coolant-flow
  identity. The CLI table and headless native GUI displayed 100.0 L/h with
  the clean label. The same GUI run displayed quality and conductivity
  in percent and nS/cm.
- The Debian 12 and Fedora 44 packages were built and installed in native
  guests. Both automatically recovered an orphan created by SIGKILL of
  the published Alpha 2 daemon and returned advancing API samples. Debian
  passed clean removal and reinstall with automatic activation and preserved
  timing. The Fedora verifier passed clean install, runtime, Alpha 1 upgrade,
  removal, payload verification and the scoped package trigger check.

## 4. Physical hardware and Arrakis

On CachyOS with kernel `7.3.8-1-cachyos`, the installed service remained enabled and active with PID **347594** and the
same API instance throughout the investigation. A read-only probe advanced
from sequence **2288 to 2289** at 1000 ms acquisition and 3000 ms staleness
settings. Preserved directory inode 268 and socket inode 269 were unchanged.
The installed service was left running and the corrected package was tested
outside the installed Arrakis instance. The final release CLI reported 53 rows on Arrakis, with 51 valid. Aqua Computer
High Flow NEXT reported flow at 36.6 L/h, water quality at 100%, and
conductivity at 292 nS/cm. The RTX 4080 reported 47 °C and 0% fan speed.
Sabine reported 28 rows, with 24 valid and four unsupported. These were
read-only runs. The prior observations remain in the
[earlier hardware report](015-independent-review-and-acceptance.md#4-hardware-validation-and-arrakis-acceptance).

### Arrakis acceptance update — 2026-12-10

Chris confirmed installation and automatic restart of the checksum-verified
Arch candidate, followed by a physical reboot and automatic service startup.
The current-boot journal shows systemd user manager PID 1252 starting the
daemon at 12:39:11 PST. The service was enabled and active with daemon PID
1265 and zero automatic restarts. Direct API queries continued on the same
instance and advanced acquisition from 305 to 306 at a 1000 ms interval
and 3000 ms stale threshold. Installed provenance matches the reviewed patch.
All three delivered package SHA-256 checksums passed.

Chris confirmed immediate live GUI readings, closing all terminal windows,
closing Sensors, tray Quit and reconnect after reopening the GUI. The tray
icon was recognizable and transparent on both light and dark panels.
An independent API timeline collected 53 successful reads with PID 1265,
zero restarts and the same API instance as the sequence went from 1046 to
1153 through GUI exits and relaunches.
[Arrakis acceptance checklist](015-arrakis-acceptance.md)

## 5. Architecture and independent review

Recovery implements the limited Decision 43 exception. The socket API remains
owner-scoped and read-only. The login-scoped user service owns acquisition
and the GUI, CLI, tray and Conky consume telemetry independently.

The independent AI code review ran on Sabine with the approved controls
`4790e4eb125c3dc7f2ed1c44c6c08c86fe98f536`. The launcher verified the
effective administrator-managed empty MCP policy. The final receipt records
a fresh, distinct read-only reviewer with approval set to `never`.
Packet SHA-256 is `506385ccfad29b9e43ca8ff1e2fefb3c4977807c3864252bd2d8ede8e0e0cb8d`.
Receipt SHA-256 is `17cb72aa51538482aaf2abca18206a8d078e717530360239d3709cc00fb06b46`.
The reviewer found no blocking or important issues. Earlier findings about
interrupted cleanup, live bindings with matching ownership records, and raw
flow label retention were corrected and rechecked. The final advisory about
outdated summaries was addressed after the freeze with documentation-only
historical notes linking to Decision 43. Those notes and this report are
outside the package and reviewed patch. Human release approval remains separate.

## 6. Remaining risks and blockers

An incomplete ownership record or
foreign runtime entry can require inspection. User-service acquisition
begins at login. The [Milestone 014 recorder reference](015-linux-stabilization.md)
and editable website source remain separate outstanding items.

## 7. Git and package status

The qualification branch is `codex/linux-stabilization`, with base
`5f575df09b191f2d217f3a31e3275238510058dd` and assessed worktree SHA-256
`5b5db0292caca59854953c3fac3dbbafd0a31e8f10cd407e184acca772dea728`.
This report documents the qualification results after freezing the proposal.
The implementation commit is `775be2d36fd9b7954f14d23e02aae36a6b5ebc33`.
The branch is pushed and open for [draft pull request review](https://github.com/lgraak/Siliconwatch/pull/17).
Contribution commits use the established DCO sign-off.

The installed archive digests matched the delivered packages, and each embeds
frozen source provenance. The final archive SHA-256 values are below.

| Package | SHA-256 |
| --- | --- |
| `siliconwatch-0.1.0-0.2.alpha.2.fc44.x86_64.rpm` | `b5e7f6a443cab3195deb9546ee6c4b1ee2173773c61a6107ca8312c213f394a2` |
| `siliconwatch-0.1.0-alpha.2-2-amd64.deb` | `3d8f29c7b5016e90cff4c7bfc67ae07862128683b2517398096fe6557305bc03` |
| `siliconwatch-0.1.0alpha.2-2-x86_64.pkg.tar.zst` | `2b96629580b54866ef7dd3e468fd22157d25fe7f9210cc70ca77f2e536b15635` |

## 8. Recommended next milestone

The next development milestone is [live sensor graphs](016-live-sensor-graphs-plan.md).
Its first acceptance slice uses bounded daemon history, a detachable line
graph, a configurable area view and several independent windows.

## 9. HANDOFF TO CHATGPT

Milestone 015 is **Complete**. Arrakis passed production package installation,
package-triggered service restart, physical reboot and desktop acceptance.
Draft PR review, CI and protected release approval remain separate.

The Arrakis service had refused an abandoned Alpha-era `api.sock` because
the old daemon never wrote the ownership record required by the installed
recovery code. The preserved directory contained only the stale socket, with
the expected owner and modes. The correction accepts that layout only under
the runtime lock, after validating identity and confirming that both stream
and datagram probes refuse the connection. The same checks protect managed
sockets. Managed cleanup removes the ownership record first so interruption
leaves a recoverable state. Systemd waits five seconds between retries and
allows four starts in 120 seconds. Foreground recovery remains opt-in.

The strict workspace suite passed 295 tests, with two opt-in tray tests
ignored. Formatting, Clippy, 13 Linux packaging tests, and eight Sabine mount
tests passed. SIGKILL fault injection verified recovery after interruption of
both managed cleanup paths. The final Arch production package passed clean
install, Alpha 1 and Alpha 2 upgrades, preservation of configuration and
explicit disablement, uninstall and reinstall, multi-user isolation, and
automatic monitoring after reboot and login in a disposable VM. The isolated
systemd smoke test verified continuing acquisition after terminal, GUI, tray
and Conky closure. Debian and Fedora also recovered actual Alpha 2 orphans in native guests.
Debian passed removal and reinstall, and Fedora passed its full package
verifier. CLI, API and native GUI checks confirmed the Aqua Computer value
and units.

Sabine independently reviewed the frozen proposal using approved controls
`4790e4eb125c3dc7f2ed1c44c6c08c86fe98f536` and the administrator-managed
empty MCP policy. The final receipt records no blocking or important findings.
Its documentation advisory was addressed with historical notes linking to
the current recovery design. The branch remains `codex/linux-stabilization`,
base `5f575df09b191f2d217f3a31e3275238510058dd`. The reviewed patch SHA-256
is `5b5db0292caca59854953c3fac3dbbafd0a31e8f10cd407e184acca772dea728`.
The branch is pushed to [draft PR #17](https://github.com/lgraak/Siliconwatch/pull/17).
The commits use DCO sign-off, consistent with the contribution history.

The installed Arrakis daemon started automatically after physical reboot at
12:39:11 PST on December 10. PID 1265 stayed enabled and active with zero
automatic restarts. The direct API probe advanced from sequence 305 to 306
at 1000 ms acquisition and 3000 ms staleness, and the installed provenance
matched the reviewed correction. Chris confirmed immediate live readings on launch, closing all terminals,
the Sensors window, explicit tray Quit, reconnect on reopening, and icon
contrast and transparency on both physical panel themes. The independent
desktop timeline recorded 53 current responses on the same daemon instance
and PID as sequence advanced from 1046 to 1153, with zero restarts while the
GUI exited and relaunched.

The next milestone plan covers bounded shared daemon history, a sensor
context menu and independent configurable graph windows with a foundation
for a persistent multi-monitor workspace. The Milestone 014 recorder
reference and editable website source remain separate outstanding items.
