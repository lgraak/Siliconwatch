# Milestone 015 — Linux stabilization audit

December 10, 2026. Status **Partial**. The number follows the Milestone 014 reference in the request. The public checkout contains milestone reports through 012.

## 1. Milestone Summary

Audit the published Linux baseline, confirm historical defects, and land narrow fixes locally. Automatic service management is the first implementation priority. The login service design and first panel target await Chris's decisions. This worktree has no merge-ready assessment.

## 2. Implementation Details

- Replaced `assets/branding/siliconwatch-icon.png` with Chris's attached RGBA PNG, byte-for-byte. The launcher package, Slint window and tray use this source. The prior RGB PNG has opaque corners.
- For [#13](https://github.com/lgraak/Siliconwatch/issues/13), `scripts/review/test_snapshot.py` identifies whether the fixture reached the launcher call and preserves strict qualification failure when live Bubblewrap support is absent.
- For [#14](https://github.com/lgraak/Siliconwatch/issues/14), `AGENTS.md` documents inspection by reviewed commit blob, sealed patch or retained verified bytes and identifies host-backed paths.
- For [#15](https://github.com/lgraak/Siliconwatch/issues/15), `tests/local_api_cli.rs` asserts the exact API values for a 1234 ms interval and a 4321 ms stale threshold without using elapsed time to infer either setting.
- No project dependencies or daemon permissions changed. GitHub issue state was read only. Recent merged PRs #16, #12, #11 and #10 provide release, review and NVML baseline context.

## 3. Verification Results

| Check | Result |
| --- | --- |
| Rust 1.85.0 formatting, workspace-wide | Passed |
| Rust 1.85.0 Clippy, workspace and all targets, warnings denied | Passed |
| Rust 1.85.0 workspace tests on host | 288 passed, zero failed, two private-bus tray tests ignored in default run |
| Private D-Bus tray tests on host | Both passed when selected explicitly |
| Strict Bubblewrap mount regression and reviewer test suite | Eight passed, zero failed or skipped |
| Functional daemon smoke | Installed Alpha 1 and rebuilt Alpha 2 each passed two isolated manual starts, cached API requests, 0600 socket mode, SIGTERM cleanup and changed instance ID on restart. Alpha 2 returned both requested timings. |
| Icon pixel check | Shared source matched the attachment exactly. Four corners stayed transparent when area-resampled to 16, 22, 24, 32, 64 and 128 px. |
| Git whitespace check | Passed |

Initial sandboxed Cargo requests could not resolve crates.io. An approved host run obtained the locked dependencies and Rust 1.85.0. A subsequent offline sandbox run passed 88 library tests and failed 16 before reaching integration tests. Socket tests rejected the mapped runtime ancestor owner or timed out waiting for startup. The host rerun passed. GUI/tray interaction on physical Wayland/X11, light/dark desktop rendering, installation and package upgrades, login/reboot and suspend/resume remain unverified. The strict local mount run exercised the uncommitted proposal and has no exact proposed-head commit or native reviewer receipt. A maintainer-selected trusted controls SHA and independent AI review remain required for merge readiness.

## 4. Hardware Validation

Arrakis ran Linux 7.3.8-1-cachyos on Intel Core i9-14900K. The rebuilt candidate discovered 43 hwmon rows. It reported 41 as OK and two as unavailable, including an external temperature and dissipated power channel. It observed 37 temperature channels and two voltage channels, with three mislabeled rows and one untyped power row making up the remainder. Example readings were CPU package 31 °C and NVMe composite temperatures of 45.85 °C and 48.85 °C. NVML initialization returned status 9 and `nvidia-smi` could not communicate with the NVIDIA driver. RTX 4080 metrics, Corsair behavior, and all Sabine/Quadro P620 checks remain unverified. The scans were read-only.

The three mislabeled Aqua Computer High Flow NEXT rows are observable on this hardware. The kernel exposes flow, water quality and conductivity through `fan1_input`, `fan2_input` and `fan3_input`. SiliconWatch applies the ordinary RPM conversion by filename. A device-specific correction must verify scaling against the kernel ABI and keep measurement identity and display semantics consistent. [Linux hwmon driver documentation](https://www.kernel.org/doc/html/next/hwmon/aquacomputer_d5next.html)

## 5. Architecture and Design Review

The recommended Alpha approach is a native systemd user service that starts at login and runs independently of the GUI. This fits Decision 43's same-UID private endpoint. Decisions 1 and 26 describe system-wide boot monitoring as the project direction. Chris's approval is needed for the Alpha login-scoped design and its package enablement policy. The present daemon refuses any existing API directory. This safely preserves another daemon's socket but also blocks recovery after an unclean exit. The service design must coordinate ownership and restart with endpoint startup, preserve persistent timing overrides, and avoid cleanup actions that could delete a live socket.

ChrisOps confirms that panels should reuse the existing cache. Conky is the first choice because it supports a small external-command client and covers X11 and Wayland. Waybar's JSON custom module is a viable alternative for compatible Wayland compositors. Use API v1 `get_info` and `get_snapshot` for discovery and reads, with refresh configuration and explicit handling of stale, unavailable and restarted states. [Conky FAQ](https://github.com/brndnmtthws/conky/wiki/FAQ), [Waybar custom module](https://man.archlinux.org/man/waybar-custom.5.en)

## 6. Known Issues and Risks

- Confirmed defects still open locally are manual daemon startup, blocked recovery after abandoned socket creation, and incorrect High Flow NEXT units. The GUI already includes bounded retry, instance-aware handshakes, stale-state presentation and settings persistence. Workspace and private D-Bus tests provide fixture evidence. Physical desktop and hardware qualification are separate.
- Milestone 014 recorder code and report are absent from the checkout, local refs and public branch tips. Recording behavior and regressions remain unverified pending the source reference.
- GitHub reports no homepage URL. The historical site report describes an external export. The current public address or editable source is needed to verify and prepare updates while preserving the design and dark-mode default.
- Final installation documentation depends on the selected service policy and tested package behavior.

## 7. Git Status

Local branch `codex/linux-stabilization` starts at `5f575df09b191f2d217f3a31e3275238510058dd`, matching public main and the Alpha 2 tag. The four implementation paths are modified and this report is new. All changes are unstaged. There is no new commit, push, pull request, release or website deployment.

## 8. Recommended Next Milestone

Qualify login-started daemon service and package lifecycle. After Chris approves the service policy, establish safe exclusive ownership and restart behavior, package the unit across supported formats, and document the opt-out and status commands. Acceptance requires clean install, login start, GUI independence, forced crash recovery without deleting a live socket, persistent interval and stale settings, and verified upgrade and uninstall behavior. Use isolated systemd sessions and disposable package environments first, then validate a real CachyOS login with hardware settings untouched.

## HANDOFF TO CHATGPT

Chris requested a comprehensive Linux stabilization pass for SiliconWatch, with automatic daemon startup first, followed by GUI and telemetry work, packaging, a Linux information panel and release readiness. The audit and several narrow fixes are complete. The overall milestone is Partial and is pending design decisions and access to the recording baseline.

Public main and the Alpha 2 tag both point to `5f575df09b191f2d217f3a31e3275238510058dd`. All three referenced GitHub issues still applied. The local changes for #13 identify whether the Bubblewrap fixture reached the launcher call, #14 document how reviewers inspect commit blobs and frozen worktree bytes, and #15 assert that API v1 reports an interval of 1234 ms and a stale threshold of 4321 ms. Chris's transparent PNG replaced the shared launcher, window and tray asset. The PNG was copied byte-for-byte, and all four corners remained transparent at six tested sizes. The issues remain open on GitHub.

Rust 1.85.0 formatting and Clippy passed. On the host, the workspace passed 288 tests. Both normally ignored private D-Bus tray tests also passed separately. The strict Bubblewrap review suite passed eight tests, including the live mount case. Installed Alpha 1 and rebuilt Alpha 2 passed isolated manual start, cached socket requests, clean SIGTERM and restart checks. Independent AI review, desktop Wayland/X11 rendering, login/reboot, packaging and upgrade qualification remain open.

The Arrakis candidate observed 43 hwmon rows on CachyOS. The Intel CPU and NVMe temperature reads worked. The scan exposed an Aqua Computer High Flow NEXT defect where three channels are mislabeled RPM because Linux exports flow, water quality and conductivity using fan attributes. NVIDIA driver communication failed during testing. RTX 4080, Corsair and Sabine telemetry remain unverified. Hardware settings were untouched.

Chris needs to approve the Alpha systemd user service and Conky or select another panel, supply the Milestone 014 recorder reference, and identify the current website or source export. The first proposed implementation milestone is service and package lifecycle qualification with safe crash recovery, stable settings and GUI independence. The local branch is `codex/linux-stabilization` with unstaged changes and no new commit, push or PR.
