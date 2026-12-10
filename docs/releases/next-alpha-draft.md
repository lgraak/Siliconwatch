# Next SiliconWatch Alpha — draft release notes

Native Arch, Debian and Fedora packages install a systemd user service. Monitoring
starts automatically when you log in, and closing the window, tray or terminal
leaves acquisition running. Use `systemctl --user status siliconwatch.service`
to inspect the service and `systemctl --user stop siliconwatch.service` to stop it.

The service recovers abandoned sockets left by older versions and limits
repeated startup attempts. Existing service disablement and supported saved
timing preferences are preserved by the qualified upgrade paths. A foreground
daemon that is still running should be stopped in its original terminal before
the upgrade. Back up settings before downgrading.

High Flow NEXT reports coolant flow in L/h, water quality in percent and
conductivity in nS/cm. The original source label and raw reading remain available
in the API. The application and tray use the transparent shield artwork. Conky
can display the daemon's cached data and reconnect after a restart.

Verify the package checksum before using your distribution's native installer.
See the [Linux install guide](../../packaging/linux/INSTALL.md) for service
commands, supported dependencies and migration details.

Monitoring remains read-only and login-scoped. Desktop tray behavior depends on
the session's StatusNotifier host. Arrakis installation and physical reboot
passed, along with desktop lifecycle and tray acceptance. Protected release
approval remains open.
