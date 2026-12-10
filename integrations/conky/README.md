# SiliconWatch telemetry in Conky

Install Conky and Python 3 from your distribution and start the SiliconWatch
user service through the package workflow. Conky is optional.

Discover sensors through the private read-only cache.

```sh
python3 /usr/share/doc/siliconwatch/conky/read-cache.py --list
```

Create `~/.config/siliconwatch/conky.json` as a JSON object whose keys are labels
for the panel and whose values are exact sensor IDs from discovery. JSON-escape
the quotation marks in an ID. IDs shown as null lack a candidate identity and
cannot be selected. A missing or ambiguous ID is displayed as unavailable.
For example, with jq installed, build a selection for the first identified
sensor labeled Package id 0.

```sh
mkdir -p ~/.config/siliconwatch
python3 /usr/share/doc/siliconwatch/conky/read-cache.py --list |
  jq '[.[] | select(.label == "Package id 0" and .id != null)][0] |
      if . == null then {} else {"CPU package": .id} end' > ~/.config/siliconwatch/conky.json
conky -c /usr/share/doc/siliconwatch/conky/conky.conf
```

Copy the example configuration to change display settings or the interval
in `texeci 5`. Use one call for the whole panel and a refresh interval at least
as long as the daemon's sampling interval. Recent Conky builds support both
X11 and Wayland. For a Wayland-only session on recent versions, set
`output_backend = 'wayland'` in the copied configuration. Conky 1.25.2
hit an upstream Wayland font assertion in testing. Conky 1.27.1 passed
with a nested Sway compositor. Consult your installed Conky documentation
for compositor support.

Each refresh reads one API v1 snapshot with a bounded timeout. A missing daemon
is retried on the next refresh. The panel displays stale and unavailable states
without a numeric reading, preserves the daemon's canonical units, and performs
no hardware acquisition. Each value shows the observation age bound and budget
at the last refresh because the panel holds that output until the next refresh.
The configuration must be a regular file of at most 32 KiB and 128 entries.
Keep both sample buffer settings at 65536 bytes so supported panel output fits.
Closing Conky does not stop the daemon. For other
panels, use the [local API contract](https://github.com/lgraak/Siliconwatch/blob/main/docs/api/local-v1.md) or the copy under the package documentation directory.
