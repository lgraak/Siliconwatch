# Milestone 016 — Live sensor graphs implementation plan

Status **Planned**. Start with a right-click sensor graph that uses the daemon's
shared history, then use that same data model for independently configured
windows. The [visualization plan](015-visualization-planning.md) records the
library evaluation and later chart phases.

## 1. Bounded shared history

Append once per completed acquisition in the daemon, keyed by stable sensor ID
and daemon instance. Store observation time, sequence, canonical unit and sample
status alongside each numeric value. Represent unavailable values as null with
their status and render them as gaps. Never coerce missing data to zero or connect
across gaps. Use a new series when identity or canonical measurement changes.
Retain ephemeral identity only within its daemon instance.

Evaluate a configurable one-hour rolling window. At a one-second interval, 100
sensors produce 360,000 points before overhead. Measure actual allocator usage
at default settings and at the fastest supported interval before choosing the
default memory cap. Enforce age, point and global byte limits during append,
including identity and container overhead. Evict oldest samples first and
report truncation. A restart resets in-memory history. Configuration and
workspace persistence do not imply telemetry persistence.

Add a bounded read-only local history query with sensor IDs, time range,
maximum resolution or point count, and a cursor bound to the daemon instance.
Define maximum request and response sizes and reject invalid ranges early.
Copy only requested data under the history lock and serialize outside it.
Reuse existing peer credentials and request timeouts. Keep snapshot polling
and old clients compatible and verify that history reads never initiate hardware
sampling. Downsample to viewport width while preserving extrema and gaps.

## 2. Live windows and visualization choices

Add a sensor-row context action that opens a detachable graph. Start with
line and area views over the same data, then add bars, gauges and digital
readouts with sparklines via the same view settings. Each window has its own
sensor selection, title, colors, scale, thresholds, time range and chart type.
Changing chart type keeps the shared history and active time range. Enforce
compatible units for multiple series. Add later chart types only with
defined measurement semantics.

Evaluate Plotters with the existing Slint and Rust pins using a minimal-feature
rendering prototype. Measure render cost with multiple windows before adopting a
dependency. Keep graph refresh and rendering independent of acquisition.
Coalesce overlapping requests, cap redraw frequency, avoid rendering hidden
windows and bound memory per viewport. On daemon reconnect, identify the new
instance and explicitly mark the history boundary.

## 3. Workspace foundation

Version workspace settings separately from telemetry. Persist stable window
IDs, chart settings, size, monitor hint and placement where the compositor
supports it. Restore available monitors and clamp windows to visible bounds.
On compositors without absolute placement, restore the window and its settings
and allow the compositor to place it. Tolerate absent sensors and unknown
future chart options. Save atomically and test interrupted writes.

## 4. Acceptance and tests

- One acquisition feeds all graph windows. Test wraparound, concurrent
  readers, unavailable samples, identity changes, daemon restart, and
  memory and response limits at one hour and at the fastest sampling rate.
- Right-click creates a live graph. Open at least eight simultaneous windows,
  change one configuration and chart type, and check acquisition latency and
  memory against the no-graph baseline. Record reference hardware and explicit
  budgets before approving the rendering dependency.
- Exercise light and dark themes, unit restrictions, window closure and
  reconnect. Test workspace round trips, disconnected monitors, Wayland
  placement limits and X11 multi-monitor behavior.
- Run format, Clippy, workspace tests and independent review on the frozen
  proposal. The initial implementation stays within read-only monitoring.
  Milestone 014 recorder integration and website work have separate inputs.
