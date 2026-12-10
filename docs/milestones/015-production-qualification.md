# Milestone 015 — production qualification

December 10, 2026. Status **Partial**. Historical record of the first production
qualification artifacts. This records the follow-up to the
[stabilization continuation](015-linux-stabilization.md).

## 1. Milestone Summary

Built optimized Arch, Debian and Fedora candidates, performed real native
package transactions in disposable VMs, and retested Arrakis and Sabine telemetry. Arrakis installation,
its physical reboot and tray appearance, and the independent review remain
open. Visualization implementation has not started.

## 2. Implementation Details

The production build uses Rust 1.85.0, the locked dependency graph, native
release optimization, and the license files derived from the checksum-pinned
Alpha 1 distribution. The base commit and full working-tree patch digest are
recorded in the unpublished package provenance. The native packaging revision
is 2 so the candidate upgrades the published Alpha 2 rather than sharing its
version. Rust dependencies and hardware control behavior did not change.

Real pacman installation exposed a service hook that attempted enrollment
without a usable user manager connection. Package hooks now resolve the
installing account's logind runtime path and run systemctl as that user
against its bus. A separate offline enable path handles known installing
accounts without a running manager. Arch and Debian recognize the published
Alpha 1 and Alpha 2 foreground-only versions for migration enrollment.
Existing managed upgrades use try-restart without enabling. The native
archive checks now expect the actual maintainer hooks. A legacy foreground
daemon is stopped by its operator before migration.

The [Arrakis checklist](015-arrakis-acceptance.md) and the
[visualization planning record](015-visualization-planning.md) are separate
deliverables. Layout recovery and a bounded shared-history line graph lead
the latter plan, with further visualization types queued.

## 3. Verification Results

### Arch native package and real systemd

The optimized Arch package installed via pacman in an Arch Linux guest under
software emulation. The disposable guest used an official checksum-verified
cloud image and two distinct PAM SSH logins. The package version is
`0.1.0alpha.2-2`, with SHA-256
`6f215d1ed544ca10d011d0adbfcc49a059f1b6be558ebec24b48841142dce35a`.
Package and API evidence records:

- Clean install enrolled and activated the daemon in the installing user's
  active systemd manager. The API was immediately readable and advanced.
- Upgrades from both published Alpha 1 and Alpha 2 succeeded after clean
  foreground shutdown. Each enrolled the service, and the saved settings
  and timing drop-in survived.
- Actual increase from native revision 2 to a test-only packaging revision 3
  preserved a disabled, inactive service.
- Removal stopped the unit and removed the installed unit file and socket.
  Reinstallation activated monitoring and preserved the settings and drop-in.
- Closing a controlling terminal left the installed daemon at PID 1131 and
  API instance `414720cc…`. The sequence advanced from 1→2 before closure to
  3→4 after closure.
- Simultaneous users had distinct daemon PIDs and API instances. The second
  user received permission denial when connecting to the first user's socket.
- Guest reboot changed the boot ID from `5240faf0…` to `21e7cf3e…`. The
  final exact package started on login, returning PID 559 and fresh instance
  `b4dd396c…`. Acquisition advanced from sequence 1→2 with the retained
  1234 ms interval and 4321 ms stale threshold.
- The installed desktop entry opened the real Sensors window in a virtual
  X11 session. Closing it left PID 856 and instance `41233607…` unchanged.
  Observations advanced from sequence 3→4 before GUI launch to 16→17 after
  window closure. Arrakis was not rebooted and its desktop session remained
  active.

The earlier native GUI/tray closure and crash recovery probes remain in the
[stabilization continuation](015-linux-stabilization.md). The guest tests used
a virtual X11 session for package GUI testing. Physical panel appearance was not tested.

### Debian and Fedora

The optimized Debian 12 build produced `0.1.0~alpha.2-2` with SHA-256
`b0eb0fd353e2045abe197692e2436f2f76f33031a3195448548c6db193bdf45f`.
The exact archive passed real apt clean install and automatic activation,
removal and reinstall, and upgrades from the published Alpha 1 and Alpha 2
packages. The enabled service advanced its cache sequence and retained
the 1234 ms interval and 4321 ms stale threshold after those upgrades.

The native Fedora 44 RPM `0.1.0-0.2.alpha.2.fc44` had SHA-256
`d675ebe23eb5b669bb2250d4d58d3f1581fa3e48c30b627ce1d3b8114f971f13`.
DNF passed clean install with immediate enrollment and activation, removal,
reinstall, and upgrades from both published Alphas. The legacy RPM upgrade
used the documented one-time per-user enable step. Effective timings and
the saved drop-in survived. Staging now accounts for Fedora's canonical
`/usr/bin/sh` shebang before hashing, and a complete extraction of the native
RPM matched the staged payload byte-for-byte.

### Automated checks and review

Rust 1.85 formatting and all-target, all-feature Clippy passed. Nine packaging
checks and eight strict Bubblewrap checks and 27 release workflow tests passed. The prior continuation's
290 workspace tests and two additional private D-Bus tray checks were against
the same application source. The current changes are confined to package
scripts and documentation.

Standard source preparation refused the workstation's current sparse index
digest. Comparison with the published Alpha 2 archive showed that the index
digest was the sole inventory difference. Preparation passed with a separate
Cargo cache populated with checksum-verified published index rows. The review
gate and the live Cargo cache were left intact.

## 4. Hardware Validation

A read-only optimized scan on Arrakis found 53 sensors with no provider warnings.
The restored RTX 4080 driver returned temperature, utilization, memory, clock,
power, performance state and fan percentage. A temporary unit in the real
Arrakis user manager published API sequence 1→2. Its snapshot included 23.6 L/h
coolant flow, 100% water quality, 295 nS/cm conductivity, 38.46 °C coolant and an
RTX 4080 reading of 52 °C with 0% fan. The Aqua Computer rows carried their
corrected measurement identities. The unsupported external coolant and
dissipated-power readings remained unavailable. No hardware settings changed.

Arrakis was still using its existing package. The tool process runs with
`no_new_privs`, so it cannot use sudo to install the production candidate.
Physical GUI and tray light/dark rendering after installation and the Arrakis
reboot acceptance remain open. Sabine was reachable over SSH after its fingerprint was verified and the
task-specific key was installed. The same optimized CLI returned 28 rows
with zero provider warnings on CachyOS 7.3.8 with an i7-10700 and a Quadro
P620. The GPU returned 43 °C and 0% utilization. Fan speed and power returned
no value and were explicitly unsupported, with their percentage and watt
measurement identities left intact. No software was installed for the scan.

## 5. Architecture and Design Review

The systemd user manager owns lifecycle. Package transactions use the
installing account and existing user bus, retaining Decision 43's same-UID
socket boundary. Enrollment targets the native user's manager and preserves
the policy against implicit lingering. The package and raw local telemetry
formats are unchanged apart from the new service files and the previously
documented additive measurement semantics.

## 6. Known Issues, Review Host and Risks

The independent review still requires an already qualified host. Use a Linux
host with Python 3.11+, system Git, Codex CLI, and Bubblewrap with unprivileged
user namespaces and temporary overlay support. A system administrator must
already have configured `/etc/codex/requirements.toml` to enforce an empty
MCP allowlist, represented by an empty `[mcp_servers]` table in the compatible
policy. Keep any other administrator policy intact. Provide a normal read-only
Codex file login or an existing `CODEX_API_KEY` through the host's approved
credential path. The version must emit the native policy-denial, fresh child
identity, loaded instructions, read-only sandbox and denied approvals evidence
required by the verifier. Sabine has Python 3.14.10 and Bubblewrap 0.13.1.
Codex CLI 0.174.0 is present and its normal ChatGPT file login is readable
after Chris completed sign-in. The administrator's requirements file was
still absent at the last check. Prior
strict mount evidence does not establish current policy compliance. The
trusted standalone checkout was restored at `/home/aeons/Projects/Siliconwatch`,
owned by `aeons`, and pinned to the approved controls commit. Its seven strict
Bubblewrap tests passed on Sabine in the current session. The policy and Codex
preflight still failed, so the native launcher was not invoked.

Use a trusted standalone checkout and the selected controls SHA
`4790e4eb125c3dc7f2ed1c44c6c08c86fe98f536`. Verify the trusted launcher bytes
and run its strict mount regression on the review host. Keep the packet and
receipt outside the checkout, then run:

```sh
python3 -I /path/to/trusted/scripts/review/launch.py \
  --repo /path/to/trusted --source /path/to/source \
  4790e4eb125c3dc7f2ed1c44c6c08c86fe98f536 \
  < /path/to/review-packet.txt > /path/to/review-receipt.json
```

Use the actual native receipt to record findings and dispositions. A native
review receipt is absent. The matching Milestone 014 source and website
editable export remain blocked for their own workstreams.

## 7. Git Status

Branch `codex/linux-stabilization`, base
`5f575df09b191f2d217f3a31e3275238510058dd`. All changes are local and unstaged.
Prior reports and frozen patches were retained. No commit, push, pull request,
merge, release or website deployment was made.

## 8. Recommended Next Milestone

Close the remaining Milestone 015 gates with Arrakis installed-package
acceptance and the native independent review. Validate desktop behavior before
and after an explicitly approved reboot. Then begin the bounded shared-history
and restorable line-graph slice described in the [visualization plan](015-visualization-planning.md).


## HANDOFF TO CHATGPT

Chris asked to qualify the production SiliconWatch packages and the independent
systemd daemon before starting visualizations. We built optimized packages with
Rust 1.85 and reviewed dependency notices. The current Arch candidate is
`0.1.0alpha.2-2`. Its SHA-256 is
`6f215d1ed544ca10d011d0adbfcc49a059f1b6be558ebec24b48841142dce35a`.
The native Debian 12 and Fedora 44 packages were also built and installed in
disposable guests. Their digests and corresponding source are in the
qualification artifacts.

Real package transactions passed clean install, immediate service enrollment
and activation, removal, reinstall and upgrades from published Alpha 1 and
Alpha 2. Arch and Debian enrolled the installing user automatically during
legacy migration. Fedora used the documented one-time enable step for that
legacy upgrade. Timing overrides survived. The Arch test preserved an
explicitly disabled service on an increasing-version upgrade and denied a
second user access to the first user's socket while both daemons ran. In
virtual X11, launching and closing the installed GUI left the daemon's PID
and API instance unchanged while readings kept advancing. The exact final
Arch package started on login after a guest-only reboot, with the configured
1234 ms interval and 4321 ms stale threshold intact.

Arrakis's RTX 4080 and Aqua Computer readings passed direct acquisition and
an advancing API snapshot from a temporary optimized service. Sabine's
Quadro P620 reported 43 °C; fan and power remained explicitly unsupported.
Sabine accepted the fingerprint-pinned SSH connection, has a trusted
checkout at the approved control revision, and passed seven strict Bubblewrap
tests. Codex CLI 0.174.0 and file-based ChatGPT sign-in are available. The
administrator-managed empty MCP policy was still absent. The native review
therefore has no receipt or findings.

Milestone 015 remains Partial. Arrakis still needs installed-package and
physical light/dark tray acceptance, followed by a separately approved
reboot. Finish the native independent review before release. The work is
unstaged on `codex/linux-stabilization` at base
`5f575df09b191f2d217f3a31e3275238510058dd`. No commit, push, merge, release or
website deployment was made. The recorder reference and editable website
source remain missing. Use the recorded visualization plan only after
stabilization closes.
