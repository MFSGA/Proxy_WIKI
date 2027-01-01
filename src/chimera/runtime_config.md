# Clash Runtime Configuration

The active profile is an input, not the final core configuration. Compare the
generated snapshot with the profile before diagnosing a core startup failure.

## Inputs and Selection

The desktop backend prepares a `RuntimeBuildInput` containing typed profiles,
Clash settings, application settings and resolved port bindings. The shared
builder selects one profile ID from `profiles.current`, or a bare execution
target when no ID is selected. Do not interpret the legacy Tauri profile
mapping helper as the current build algorithm.

The build service freezes content, including staged edits, before executing
the pipeline. A preview can therefore differ from profile files on disk.

## Building the Snapshot

1. Validate profiles and the selected core's transparent proxy settings.
   Transparent proxy mode requires service mode. Managed DNS and hosts settings
   are rejected when the selected core ignores those keys.
2. Prepare overrides, resolved ports, field filtering, TUN and DNS parameters.
   Built-in transforms depend on both the selected core and
   `enable_builtin_enhanced`.
3. Execute the pipeline with the captured content and script runner. Check the
   final configuration for values unsupported by the selected core.
4. In strict mode, reject transform failures and retain diagnostic logs.
   A successful build produces a revisioned runtime snapshot. It does not by
   itself establish that the running process accepted that revision.

## From Edit to Running Process

There are two decisions. First, Desktop classifies the edit in
`backend/chimera-core/src/state/mutation/impact.rs`. Then the manager
compares the candidate with the running instance. A request to reconcile
does **not** promise an in-place reload.

| Desktop edit | Impact |
| --- | --- |
| Toggle service mode | HostSwitch takes precedence over a simultaneous core change. |
| Select a different core on the same host | CoreSwap. |
| Change active TUN, port, controller or managed DNS inputs | Reconcile. DNS and hosts drafts alone do not count until managed. |
| Refresh a file used by the current profile | Reconcile even if the path is unchanged. |
| Edit the dashboard list | No core rebuild. Connection interruption after apply is also a separate action. |

For a running instance, the pinned runtime's
`crates/chimera-core-manager/src/config/mihomo.rs::classify` first checks
the process specification. A changed process specification selects Switch.
Otherwise the core kind matters:

- **Chimera Client and Clash Rust:** both source and effective documents must
  match for Noop. A difference in either selects Switch, even if the core
  independently exposes a reload API.
- **Mihomo:** the classifier tests show an isolated `allow-lan` toggle as
  Patch, changed rules as Reload, and controller, secret, DNS listener or
  unknown field changes as Switch. These are individual cases, not a promise
  for a combined edit.
- **Meow:** delegated to its own classifier; do not apply the Mihomo table.

In `manager/apply.rs`, a patch is verified after submission. A failed switch
can restore a previous revision. Treat `RolledBack` as recovery, not as
confirmation of the requested configuration. Compare the applied revision
with the requested one before reporting success.

## Troubleshooting

- Unexpected listener: compare resolved bindings and overrides with the profile.
- Missing field: inspect `enable_clash_fields`, selected core and transform logs.
- Preview differs from runtime: compare staged content, snapshot revision and
  the active process. Check [service ownership](./service-mode.md) separately.

## Source Anchors

Paths relative to the Chimera desktop repository:

- `backend/chimera-core/src/client/runtime_build.rs`: content capture, strict
  validation and snapshot construction.
- `backend/chimera-profile-transform/src/runtime_builder.rs`: input checks,
  target selection, built-ins and execution.
- `backend/tauri/src/enhance/runtime_builder.rs`: desktop re-exports and tests.
