# Arrakis installed-service acceptance

Use this checklist after the isolated package qualification and independent
review. The approval to reboot Arrakis remains a separate decision. Keep the
previous package and back up your SiliconWatch settings before upgrading.

1. If you still have a foreground SiliconWatch daemon, stop it in its original
   terminal with Ctrl-C. Use the package path and SHA-256 from the qualification
   handoff, verify the hash, then run `sudo pacman -U /path/to/package.pkg.tar.zst`
   from your logged-in Arrakis account.
2. Launch SiliconWatch from the application menu. Verify that a current sensor
   observation appears without running a daemon command. Record the service state
   and PID with `systemctl --user show siliconwatch.service -p UnitFileState -p ActiveState -p MainPID`.
   Expect `enabled`, `active`, and a nonzero PID. In Settings, confirm the effective
   sampling interval and stale threshold.
3. Close terminal windows, then close the Sensors window and quit through the
   tray menu. Reopen SiliconWatch and verify live readings return. Confirm the
   service still has the original PID. Record advancing cache acquisition
   sequence numbers with the API probe supplied with the qualification handoff.
4. On a separately approved reboot, log in normally. Launch SiliconWatch from the
   application menu before opening a terminal. It should obtain current readings.
   Later record the new boot ID from `cat /proc/sys/kernel/random/boot_id`, the
   enabled and active service state, a fresh API instance, and advancing sequence
   numbers. Use `journalctl --user -u siliconwatch.service -b --no-pager` for startup
   evidence.
5. Verify the tray icon on both light and dark desktop panels. Confirm the
   High Flow NEXT rows show L/h, %, nS/cm and °C. Check that the RTX 4080 fan
   reading is shown in percent. Use the standard service commands in the
   [install guide](../../packaging/linux/INSTALL.md) if monitoring needs to stop.

Record if the desktop session or package transaction had an unavailable user
manager. The package's offline enrollment can take effect at the next login.

## Recorded acceptance — December 10, 2026

| Check | Result |
| --- | --- |
| Arch candidate installation and package-triggered restart | Confirmed by Chris |
| Physical reboot and automatic startup | Passed. Current-boot journal shows 12:39:11 PST, manager PID 1252 and daemon PID 1265 |
| Service and sample progress | Enabled and active, zero automatic restarts, same API instance advanced from 305 to 306 |
| API timing and build identity | 1000 ms interval and 3000 ms stale threshold. Installed provenance matches reviewed patch |
| Immediate live readings from application-menu launch | Passed per Chris |
| All terminals closed, GUI closed and tray Quit | Passed per Chris. Read-only timeline retained PID 1265 and the same API instance through GUI exits and relaunches |
| Reopen GUI and reconnect to the same daemon | Passed per Chris |
| Transparent tray icon against light and dark panels | Passed per Chris |

The earlier procedure is retained for subsequent installed-package acceptance runs.


The observed desktop timeline retained PID 1265, zero restarts, and API
instance `023e0027e6ef00340b3f37cac6f0d22c` from 12:56:37 to 12:58:24 PST.
All 53 reads returned current telemetry and sequence advanced from 1046 to
1153 while GUI processes exited and relaunched. Chris confirmed the sequence
of desktop actions and tray appearance. The API timeline does not identify
individual keyboard or tray actions.
