# Next feature milestone — persistent monitoring workspace

Plan approved for follow-up after Milestone 015 package and daemon qualification.
No visualization implementation is in scope during stabilization.

## First vertical slice

Use a bounded shared history maintained by the daemon, with a read-only local
query contract for observations and stable sensor identities. Keep chart-specific
preferences separate from history. Right-click a sensor to open a detachable line
graph. Allow multiple simultaneous graph windows with independent configuration.
Persist chart choices, window sizes, monitor assignments, and positions. Restore
the prior workspace on startup and restore positions where the compositor allows
client placement. Keep the GUI and graph windows independent of systemd service
lifetime. Test bounded memory, acquisition latency and renderer cost with multiple
active windows. No visualization owns another hardware polling loop.

## Visualization phases

1. Line, area and bar graphs, radial or linear gauges and digital readouts with
   sparklines. Support changing visualizations without losing historical samples.
   Provide per-chart titles, colors, units, scaling, thresholds and time ranges.
   Use compatible units for multi-sensor displays and explicit domains for gauges.
2. Heatmaps, donut charts and stacked area graphs. Use common bins and scales
   where needed. Require additive quantities for stacking and a defined common
   whole for donut charts.
3. Histograms, scatter plots and correlation. Define binning, shared sampling
   timestamps, missing data and statistical interpretation before presenting
   results.

Support light and dark themes from the first slice. Acceptance includes
round-trip workspace restore and chart switching with preserved history, as
well as desktop testing on X11 and Wayland.

## Plotting library review — December 10, 2026

| Option | Fit | Qualification needed |
| --- | --- | --- |
| [Plotters](https://github.com/plotters-rs/plotters) | Slint's [official Rust example](https://github.com/slint-ui/slint/tree/master/examples/plotter) renders Plotters output into a Slint image. That path avoids changing the existing Winit/FemtoVG backend. Start library evaluation here. | Verify Rust 1.85 and Slint 1.13.1 with minimal backend features. Measure render-buffer allocation and concurrent refresh cost. Slint would own interactive selection, zoom and accessibility. |
| [SlintPlot](https://github.com/trondegil/slintplot) | Native Slint components and a broader chart set. The inspected default branch declares Rust 1.88 and Slint 1.18, above SiliconWatch's current pins. | Check older releases and maintenance before considering a compatible dependency. A platform upgrade would need its own approval and package qualification. |
| [Slint realtime plotting experiment](https://github.com/okhsunrog/slint_realtime_plotting_experiments) | Shows a reusable high-rate buffer and GPU drawing approach. The example is coupled to Slint's WGPU backend. | Keep it as benchmark reference. Changing renderers would widen compatibility and packaging work for the first milestone. |

The repositories were unarchived when checked. The latest reported pushes
were April 13, 2026 for Plotters, November 12, 2026 for SlintPlot, and
October 29, 2026 for the WGPU experiment. Check tagged package activity
and compatibility in the first rendering spike. Keep this evaluation
read-only until daemon qualification is accepted.
