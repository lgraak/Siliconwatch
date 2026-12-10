# Milestone 015 — Independent review and production qualification

## 1. Milestone summary

2026-12-10. Status **Partial** pending physical Arrakis acceptance. This
continuation supersedes the package results and review status in
[the earlier qualification run](015-production-qualification.md). The goal is
an independent login-scoped monitoring service with production packages that
preserve user settings and service choices.

The endpoint recovery summary below is historical. See
[Decision 43](../DESIGN_DECISIONS.md#43-local-api-permissions--approved-for-alpha-1-current-user-reads-broader-policy-pending)
and the [legacy socket correction](015-legacy-socket-recovery.md) for current behavior.

## 2. Implementation details

- Reused the common package lifecycle helper. Fedora now enrolls the installing
  account on a published legacy upgrade via a version-scoped RPM trigger. The
  repository verifier checks that exact trigger and rejects additional scriptlets
  in the trigger inventory. The installer reloads the user manager before
  enabling the service. A reachable-manager activation failure prints a
  service diagnostic and does not take the offline enrollment path.
- Migrated saved Alpha timings as private one-time defaults. Explicit service
  timing settings win over those defaults. Unrelated drop-ins are unaffected,
  and upgrades can persist the profile for a subsequent login with no active
  manager. A GUI-only configuration location and unsaved foreground arguments
  still require the documented manual timing override.
- Restricted automatic endpoint cleanup to a private socket whose identity
  matches a SiliconWatch ownership record under the daemon's runtime lock.
  Strengthened Aqua Computer identity coverage and bounded Conky input.
  Conky includes the age bound at its last refresh. Its reconnect smoke checks
  now use separate output windows for the deliberate outage and restart.
- Important files include `packaging/linux/service-lifecycle`,
  `packaging/linux/siliconwatch.service`, `packaging/linux/container.sh`,
  `packaging/linux/fedora/siliconwatch.spec`, `src/local_api/os.rs`,
  `gui/src/main.rs`, and `integrations/conky/read-cache.py`.
  No dependency was added. The daemon reports systemd readiness after binding
  the local API socket and creating the API worker.

## 3. Verification results

- Optimized Rust 1.85.0 production PKGBUILD, DEB and RPM builds. Native
  transactions in disposable Arch, Debian 12 and Fedora 44 guests covered clean
  install, automatic service activation, both published Alpha upgrades, saved
  timing migration, explicit disable, uninstall and reinstall. Arch and Fedora
  also exercised increasing-version managed upgrades of a disabled service.
- Arch migration covered an unrelated drop-in, a custom login
  `XDG_CONFIG_HOME`, effective runtime timing overrides and an offline Alpha 2
  transaction. The custom-path tests used spaces and a literal backslash
  online and a declared custom location offline. First login after the offline upgrade showed an enabled,
  active service with the saved 1950/5800 ms timings and sequence 1 → 2.
  Debian and Fedora also started on first login using a custom offline
  location, retained 1475/4675 ms and advanced from sequence 1 → 2.
- The host smoke test used an isolated temporary service and test data. Terminal
  hangup, closing the native GUI, using the tray Quit action, and exiting Conky
  left acquisition running. SIGKILL triggered a systemd restart. The native
  X11 and nested Sway/Wayland tests render the eleventh Conky row after a real
  outage and reconnect. The Wayland run exercised the documented
  `output_backend = 'wayland'` setting with Conky 1.27.1.
- Formatting, Clippy with warnings denied and workspace checks passed. Native
  workspace tests reported 290 passed, zero failed and two opt-in tray tests
  excluded from that count. Package tests passed 13, Conky tests passed three,
  release workflow tests passed 24. The exact proposed worktree passed eight
  strict live review mount checks on Sabine.

- The exact Arch package opened Sensors through its installed desktop entry.
  The guest reboot changed the boot ID, and login with lingering disabled
  restored service PID 404 with acquisition sequence 1 → 2. A separate
  post-login check showed unchanged daemon PID and instance across terminal
  closure and denied socket access across two simultaneously active users.
- The exact Fedora RPM passed the repository release verifier in an isolated
  Fedora guest, including trigger policy, installed file inventory, linkage,
  foreground GUI smoke, published Alpha 1 upgrade, and removal. The separate
  live-manager Fedora transactions covered both published Alphas at 1475/4675 ms
  and disablement during an increasing-version upgrade.
- The three candidate archives and the increasing-version Fedora fixture all
  embed frozen patch `f962b3b3a801869d5b406041ec5526b2a87f38a5c9351ded8873e69323c59abe`.
  The [tested artifact provenance](../../target/milestone-015/evidence/tested-artifact-provenance.log)
  records hashes read directly in the native guests. The release verifier's
  [Fedora receipt](../../target/milestone-015/evidence/fedora-install-receipt.json)
  binds the RPM tested by that verifier.

| Native artifact | SHA-256 |
| --- | --- |
| Arch `0.1.0alpha.2-2` | `3257a1218008927948a02e72f0dc05cd8604ada8e35cca88e352e30760ea9219` |
| Debian `0.1.0~alpha.2-2` | `545eb5ec1addb2e63085b92273712a1a1ff995bb3cda323bcb39c38e2710b16a` |
| Fedora `0.1.0-0.2.alpha.2.fc44` | `6c97f6ce377cd2bcc2049140cbed9e0123d03426563cc01a6e6bbf3cbe648282` |
| Fedora managed-upgrade fixture `0.1.0-0.3.alpha.2.fc44` | `7795ab4cc224132d2199c6c6918bbd8a07a3058058d7aea4de8a3b6518a81db1` |

### Independent AI code review

Sabine's trusted checkout and Git directory were owned by the review account.
Python 3.14.10, Bubblewrap 0.13.1 and Codex CLI 0.174.0 passed prerequisites.
The launcher confirmed the effective administrator-managed empty MCP policy in
root-owned mode-0644 `/etc/codex/requirements.toml`. The receipt identifies a
fresh read-only `reviewer` with a distinct coordinator and approval policy
`never`. It records zero blocking code findings.

- Control commit `4790e4eb125c3dc7f2ed1c44c6c08c86fe98f536`
- Frozen patch SHA-256 `f962b3b3a801869d5b406041ec5526b2a87f38a5c9351ded8873e69323c59abe`
- Review packet SHA-256 `8aabc25a05dd27ced4046dd751da6d9b2e403c6214828cb55b31c12cd31a5e37`
- [Verified receipt](../../target/milestone-015/review/sabine-review-receipt.json)
  SHA-256 `3eba1f4396d2531ac88a9666eee198da44f696f93835ac24f767b9ba142b60d4`

The final review's important evidence item is resolved by the package digests
and embedded provenance above. During review we corrected Fedora legacy
enrollment, persistence and precedence of migrated timings, custom XDG path
handling, online API readiness and diagnostics, safe socket recovery and
Conky bounds. Additional executed probes cover the advisory cases for exact
Aqua Computer identity tuples across two fixture numberings and both failed
reload paths. The documented Wayland backend passed the separate nested Sway
smoke. Those three advisory checks are supplemental to the reusable test
suite. [Advisory evidence](../../target/milestone-015/evidence/reviewer-advisory-probes.log)

## 4. Hardware validation and Arrakis acceptance

The exact candidate daemon binary was exercised on Arrakis using a private
temporary systemd user unit. The API was active, with acquisition sequence
1 → 2. CLI inventory reported 53 rows, 51 with valid readings. The High Flow
NEXT reported 28.9 L/h, 100% quality, 294 nS/cm conductivity and 39.17 °C coolant
temperature with separate measurement identities. The operational RTX 4080
reported 53 °C and a fan reading of 0%. Sabine reported 28 rows, 24 valid, and
45 °C on its Quadro P620. The driver's unsupported P620 fan and power rows
kept their status and units. No hardware, driver or firmware setting changed.

Arrakis still has Alpha 1 installed. The execution environment sets
`no_new_privs`, so it cannot elevate through `sudo` to install the candidate.
The desktop acceptance left to run covers the installed unit, its response
before launching a terminal, terminal and client closure, physical tray
appearance in light and dark, and reboot followed by normal login. The reboot
requires Chris's explicit approval. Follow the
[Arrakis acceptance checklist](015-arrakis-acceptance.md).

## 5. Architecture and design

The acquisition engine remains a read-only systemd user service. The launcher
hands control to the daemon through `exec`, and hardware polling has no GUI or
shell-session lifetime dependency. CLI, GUI, tray and external panels remain
ordinary consumers. The local API keeps the same UID, runtime namespace and
credential checks. Decision 43 records the limited crash recovery exception.
System-wide monitoring before login remains future work.

## 6. Known issues and risks

Interrupted endpoint creation or cleanup can leave an incomplete ownership
record that requires operator inspection. A legacy timing supplied only in a
foreground command has no durable source to migrate. An offline transaction needs the installing account to supply its custom
configuration location if it differs from the home default. A GUI-only
custom environment may require a manual override. The Milestone 014 source reference and editable
website source remain missing for their respective workstreams.

## 7. Git status

Branch `codex/linux-stabilization`, base
`5f575df09b191f2d217f3a31e3275238510058dd`. Runtime and packaging changes are
unstaged, with no commit, push, pull request, merge, release or site deployment.
The saved handoff is a documentation update after the runtime snapshot.

## 8. Recommended next milestone

Complete the physical Arrakis checklist before starting the
[persistent monitoring workspace](015-visualization-planning.md).
Start that milestone with bounded shared history, a detachable right-click
line graph and restoration of multiple independent window configurations.
Acceptance includes stable sensor identities, bounded memory and refresh cost,
and no additional hardware polling. The plan evaluates existing Slint-compatible
plotting options and records all requested chart phases.

## HANDOFF TO CHATGPT

Milestone 015 remains Partial. Sabine completed the independent AI code review
under the approved controls and reported zero blocking code findings. The
launcher verified the administrator-managed empty MCP policy and ran the named
reviewer in a fresh read-only context with approvals denied. The last review
requested proof of the actual tested archive hashes and source provenance.
I verified both directly in the three native guests and recorded the Fedora
managed-upgrade fixture as well. The JSON receipt and evidence are saved under
`target/milestone-015`.

Real production packages passed clean installation, automatic user-service
activation, upgrades from both published Alphas, disable preservation, removal
and reinstall on Arch, Debian 12 and Fedora 44. Fedora also passed the complete
repository release verifier. Offline first-login tests restored monitoring
with custom configuration paths. The exact Arch guest package resumed after
reboot with lingering disabled, retained its monitoring interval and stale
threshold, and denied cross-user API access. Native smoke tests covered terminal,
GUI, tray and Conky closure, safe SIGKILL recovery, and both deliberate startup
failure and healthy API readiness. The Conky panel displayed its eleventh
sensor before and after reconnect in X11 and nested Wayland. Formatting,
denied-warning Clippy, 290 workspace tests, 13 package tests, three Conky
tests, 24 release tests, and eight strict Sabine mount tests passed.

Arrakis still has Alpha 1 installed. The exact new daemon binary reported
advancing acquisition from a private temporary unit and preserved the correct
High Flow NEXT units and RTX 4080 telemetry. Sabine also passed read-only
hardware checks. Codex cannot elevate to install the production package on
Arrakis. Chris needs to install the verified Arch candidate, test the real
desktop and physical tray in both themes, and arrange a separately approved
reboot and login. Hold release until those acceptance checks pass. The
Milestone 014 source reference and editable website source remain separate
blockers.

The work is unstaged on `codex/linux-stabilization` at base
`5f575df09b191f2d217f3a31e3275238510058dd`. The reviewed patch SHA-256 is
`f962b3b3a801869d5b406041ec5526b2a87f38a5c9351ded8873e69323c59abe`.
The handoff is a documentation addition after the frozen source review.
No commit, push, merge, release or website deployment was made. Visualization
planning is recorded for after stabilization qualification.
