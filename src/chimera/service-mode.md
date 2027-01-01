# Service Mode Configuration

## Scope

Service mode changes **who owns the client core process**. It does not add proxy
protocol features and it does not change rule, DNS, or outbound semantics.

In foreground mode the desktop application starts and owns the selected core
process directly. In service mode the desktop application delegates core
lifecycle to `Chimera_Service` over local IPC.

```text
Foreground mode

Chimera desktop
      |
      +--> selected core process

Service mode

Chimera desktop
      |
      v
local IPC
      |
      v
chimera-service
      |
      +--> selected core process
```

## Source Boundaries

The desktop-side integration lives primarily under:

- `Chimera/backend/tauri/src/core/clash/core.rs`,
- `Chimera/backend/tauri/src/core/service/`,
- `Chimera/backend/tauri/src/config/chimera/mod.rs`.

The desktop workspace pins `chimera-ipc` via `backend/Cargo.toml` to
`backend/chimera-runtime/chimera_ipc`. Check routes in the same checkout
under `crates/chimera-service-runtime/src/server/` before relying on an
endpoint. A separate `Chimera_Service` checkout may be a different revision.

## Current IPC Surface

The standalone `Chimera_Service` checkout exposes these operations under
`chimera_service/src/server/routing/`:

| Endpoint | Purpose |
| --- | --- |
| `GET /status` | Read service/runtime/core status. |
| `POST /core/start` | Start a selected core using a supplied config path. |
| `POST /core/stop` | Stop the running core. |
| `POST /core/restart` | Restart the managed core. |
| `POST /network/set_dns` | Set DNS on the default hardware port on macOS; other platforms return HTTP 501 for a valid request. |

The IPC crate also contains WebSocket event definitions and log-related API
surfaces. Treat these as local control-plane interfaces, not as remote proxy
protocols.

## Foreground vs Service Mode

| Property | Foreground | Service mode |
| --- | --- | --- |
| Core owner | Desktop process | `chimera-service` |
| Lifecycle calls | Direct child-process management | IPC requests to the service |
| Privilege boundary | Desktop/user process | Privileged service boundary |
| Config generation | Desktop | Desktop |
| Proxy protocol implementation | Selected core | Selected core |
| GUI/controller role | Directly manages core | Sends requests and observes service/core state |

## Two Service Contracts

The standalone start handler passes `core_type` and `config_file` to the
manager. A manager error returns HTTP 500; a successful call returns HTTP
200. Check the service account's access to the file for this contract.

Desktop instead pins `backend/chimera-runtime` at `9267c866d3a0` in the
[inspected checkout](../implementation-status.md). Its service registers
both the earlier operations and a V2 interface. Trace
`backend/chimera-core/src/actor_v2/endpoint.rs` on Desktop and
`crates/chimera-service-runtime/src/server/routing/core/v2.rs` in the submodule:

1. Desktop builds a candidate. The V2 reconcile command carries inline UTF-8
   configuration, core identity and optional digest, expected revision and
   local controller settings. Invalid UTF-8 fails before submission.
2. The endpoint submits a command with an operation ID. The manager compares
   an expected applied revision, when supplied, with its actual revision.
3. Desktop can wait by operation ID and query V2 status. A failed operation
   query can yield no observation. Inspect the applied revision before retrying;
   neither submission nor a missing response proves activation.

Do not send inline configuration to logs. It can contain credentials as well
as local addresses. For change classification, see
[Clash Runtime Configuration](./runtime_config.md).

## Controller Access and DNS

The service IPC endpoint and the **managed core's controller** are separate.
In the pinned runtime, `server/mod.rs::controller_access_for_host` uses
Windows SIDs for named-pipe access. On Unix it looks up the `chimera` group
and prepares `/var/run/nyanpasu-core`. Failure to prepare a usable path
leaves managed controller access unavailable. The Unix access code in
`server/controller_access.rs` sets directory mode `0750` and socket mode
`0660`, with additional Linux desktop-user handling. These modes are not
the permissions of every service IPC endpoint.

Both inspected versions of `server/routing/network.rs` gate the DNS setter
on macOS. On NixOS a 501 response from this operation does not diagnose a
broken proxy, a failed TUN setup or a dead service.

## Service Installation and Platform Managers

`Chimera_Service` uses platform service-manager integration to install, start,
stop, query, and uninstall the privileged service. Windows also has dedicated
Windows-service control code.

The exact operating-system registration details are an implementation concern
of `Chimera_Service`; the desktop application should treat the service as a
managed local control endpoint.

Do not assume GUI settings such as “start at boot”, “auto recover”, or “keep
running after GUI exit” exist merely because they are common in other proxy
applications. They should be documented only when the corresponding Chimera
setting and service behavior are present in source.

## Failure Model

Troubleshoot service mode by separating desktop, IPC, service, and core failures:

| Symptom | First boundary to inspect |
| --- | --- |
| Service is not installed or cannot start | OS service manager / installation privileges |
| GUI cannot query status | local IPC endpoint, ACL/permissions, service process |
| `/core/start` fails | core type, config path, executable availability, service-side process spawn |
| Service is healthy but proxy traffic fails | selected core logs/config/protocol path |
| Config change appears ignored | determine whether the setting needs hot reload or core restart |
| Core exits unexpectedly | service core-manager status and captured core output/logs |

A healthy `chimera-service` process does not imply a healthy proxy core, and a
healthy proxy core does not imply successful remote protocol negotiation.

## Security Boundary

Service mode introduces a privileged local control plane. Operational guidance
should therefore emphasize:

- restrict local IPC access with the repository's ACL/security mechanisms,
- do not treat a user-supplied config path as harmless input,
- keep the desktop, service, and shared IPC/types compatible,
- inspect both service logs and core logs when diagnosing privilege-related
  networking failures.

## Verification

Useful source-level checks are:

- confirm `/status` reports the expected core state,
- exercise start/stop/restart through the same IPC client used by Chimera,
- verify the V2 applied revision or, for file-based start, service file access,
- verify the selected core executable matches the requested `CoreType`,
- test privileged networking operations separately from proxy connectivity.
