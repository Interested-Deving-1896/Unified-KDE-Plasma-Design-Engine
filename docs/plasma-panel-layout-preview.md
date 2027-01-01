# Declarative Plasma panel-layout preview

The `preview_plasma_panel_layout.py` utility validates a small, JSON-only description of a proposed panel layout and prints a deterministic preview. It is intentionally **not** an importer, installer, Plasma scripting host, or configuration writer.

## Example

Run from the repository root:

```bash
python3 scripts/preview_plasma_panel_layout.py examples/plasma-panel-layout.json
```

The example declares one bottom panel with Kickoff, Task Manager, System Tray, and Digital Clock. It is a generic preview fixture; it does not assert that these widgets or dimensions are compatible with every Plasma release.

## Schema version 1

- Root keys: `schema_version`, `profile_id`, `panels`.
- Each panel has only `id`, `location`, `height`, and `widgets`.
- Locations are `top`, `bottom`, `left`, or `right`.
- Heights are integers from 24 to 256.
- Widget IDs must be from the script's explicit allow-list.
- Unknown keys, duplicate panel/widget IDs, arbitrary commands, scripts, hooks, DBus instructions, and destructive operations are rejected.

See [the example JSON](../examples/plasma-panel-layout.json).

## Safety boundary

The tool only reads the supplied JSON file and prints a plan. It does not:

- inspect or modify the current Plasma session;
- create, remove, move, or resize panels;
- run JavaScript, shell commands, DBus calls, subprocesses, or package managers;
- read or write Plasma configuration files;
- back up, restore, or apply a layout;
- request privileges or perform installation.

In particular, the KairoOS `kairo-panel.js` source audited separately removes all existing panels. This preview utility does not execute or translate that script. It only accepts the restricted declarative schema above.

A future live importer would require a separate design: inspect and snapshot the current layout, show exact changes, preserve existing panels by default, support rollback, and require explicit user confirmation. Plasma-version/widget availability validation and a real runtime compatibility test are also separate future work.
