# Implementation Status and Source Evidence

This page is the implementation-facing index for the Chimera ecosystem. It is
intentionally different from the protocol reference: protocol pages describe
what a protocol means on the wire, while this page records what the local
Chimera source trees actually parse, construct, execute, and test.

## Evidence Levels

Use the following terms consistently across this Wiki:

| Level | Meaning |
| --- | --- |
| **Parsed** | A typed configuration path accepts the option or protocol. This alone does not prove runtime support. |
| **Constructed** | Runtime code can build/register the relevant handler, listener, transport, or outbound. |
| **Implemented** | A real forwarding/data path exists for the advertised direction. |
| **Integration-tested** | The repository contains a network/integration test exercising the implementation. |
| **Interop-tested** | A test exercises Chimera against another implementation, or exercises two Chimera components together. |
| **Parsed-only** | Configuration is accepted for compatibility, but the runtime explicitly does not apply the option. |
| **Rejected** | The parser/builder deliberately rejects the option because the runtime does not support it yet. |

A protocol must not be described simply as “supported” when the available
evidence only reaches **Parsed** or **Constructed**.

## Source Checkout Snapshot

The table records the repository heads and working-tree states observed on
2026-12-31 (UTC) while maintaining this page. It is provenance, not a claim that every
feature below was re-audited at these revisions. Protocol claims should be
verified against the relevant source and tests; dirty working trees can contain
uncommitted changes beyond the listed commit.

| Repository | HEAD observed | Working tree observed | Primary role |
| --- | --- | --- | --- |
| `Chimera_Client` | `d3fe326cbf94` | Clean | Clash-family client core and local proxy runtime |
| `Chimera_Server` | `9266c1e0aa38` | Dirty | Xray-oriented inbound/server core |
| `Chimera` | `50364f93ad46` | Dirty | Desktop control plane and core lifecycle manager |
| `Chimera/backend/chimera-runtime` | `9267c866d3a0` | Clean | Desktop-pinned IPC, service runtime and core manager |
| `Chimera_Service` | `938490b52473` | Dirty | Privileged local service and core process manager |
| `AChimera` | `93b5d6de262b` | Clean | Android application embedding the Chimera client core through UniFFI |

This is a documentation checkout marker, not a release compatibility promise
or a complete feature audit. Re-check the relevant source and tests before
relying on a capability claim after protocol or runtime changes.

For the concrete tests behind interoperability claims, see
[Test Evidence and Interoperability Matrix](./test-evidence.md).

## Client and Server Protocol Matrix

The matrix is deliberately directional. `Chimera_Client` is primarily a client
core, while `Chimera_Server` is primarily an inbound/server core.

| Protocol / layer | `Chimera_Client` evidence | `Chimera_Server` evidence | Important boundary |
| --- | --- | --- | --- |
| SOCKS5 | Local inbound and outbound code exist | Inbound code exists | Client UDP ASSOCIATE creates a per-session socket via the TCP handler. |
| HTTP proxy | Local HTTP inbound exists | HTTP inbound exists | Treat HTTP proxying separately from HTTP-based transports such as XHTTP. |
| Mixed HTTP/SOCKS | Local mixed listener exists | Mixed inbound exists | SOCKS5 uses the same association handler; no static UDP listener. |
| [Shadowsocks](./protocols/shadowsocks.md) | Inbound/outbound modules; TCP and UDP integration work exists behind `shadowsocks` feature | Inbound TCP/UDP implementation behind `shadowsocks` feature | Classic `xchacha20-poly1305` is distinct from the rejected 2022 variant. |
| [AnyTLS](./protocols/anytls.md) | Inbound/outbound implementation behind `anytls`; TCP/UDP integration tests exist | No AnyTLS server protocol in the current server protocol enum | Several Client options are Parsed-only; current Chimera uses one logical stream ID per underlying connection and UoT v2 for UDP. |
| VLESS | Outbound implementation with stream, datagram, Vision, REALITY and XHTTP paths | Inbound implementation behind `vless` | The padded reader in `vision_stream.rs` rejects Direct. |
| Trojan | Outbound implementation behind `trojan` | Inbound and UDP handling behind `trojan` | Server fallback support has explicit restrictions; unsupported fallback types are rejected. |
| Hysteria 2 | Outbound implementation behind `hysteria` | QUIC inbound implementation behind `hysteria` | Server behavior has dedicated recent compatibility work; verify exact transport/version assumptions in tests. |
| VMess | No VMess outbound variant in the current Client outbound enum | AEAD VMess inbound implementation behind `vmess` | Server outbound routing does not imply a VMess outbound client implementation. |
| TUIC v5 | No TUIC outbound variant in the current Client outbound enum | QUIC inbound implementation behind `tuic` with E2E tests | Keep TUIC version-specific behavior tied to the current server implementation. |
| XHTTP | Client transport implementation used by VLESS | Server XHTTP transport with protocol/security matrix tests | Server rejects `downloadSettings` combined with `stream-one`. |
| WebSocket | Transport module behind `ws` | Transport module behind `ws` | A transport is not a proxy protocol by itself. |
| [gRPC transport](./transports/grpc-transport.md) | Not present as a current Client outbound transport module | Server transport behind `grpc_transport`; Xray-client VLESS/gRPC external E2E exists | The RPC path selects Hunk or MultiHunk. Management-gRPC compatibility tests are separate evidence and must not be confused with proxy-transport tests. |
| [HTTPUpgrade](./transports/httpupgrade.md) | No current Client outbound transport module | Server transport behind `httpupgrade`; handler unit tests and Xray-client external E2E exist | HTTP/1.1 `GET`/`101` preface then raw stream, not WebSocket framing; inbound `ed` is ignored. |
| [Dokodemo-door](./protocols/dokodemo-door.md) | Not a current Client remote outbound protocol | TCP/UDP forwarding inbound with fixed-target and Linux original-destination modes; tests/examples exist | No proxy handshake/header of its own; `followRedirect` is Linux-only and UDP rejects stream security layers. |
| TLS | Shared client transport/security support | Server security wrapper behind `tls` | TLS is a security/transport layer, not an identity-bearing proxy protocol. |
| REALITY | Client implementation under `proxy/transport/reality` | Server implementation under `reality` plus inbound wrappers | Cross-project REALITY/Vision E2E and negative tests exist in the Server repository. |

## Source Anchors

### `Chimera_Client`

The most important capability anchors are:

- `clash-lib/src/config/internal/proxy.rs`: outbound protocol enum and protocol
  configuration structures.
- `clash-lib/src/app/outbound/manager.rs`: runtime outbound registration.
- `clash-lib/src/proxy/`: concrete inbound, outbound, and transport modules.
- `clash-lib/Cargo.toml`: build-feature gates.
- `clash-lib/tests/anytls_integration_tests.rs` and
  `clash-lib/tests/shadowsocks_integration_tests.rs`: integration evidence.

See [Client build defaults](./chimera_client.md).
The binary selects library features explicitly; inspect `clash-bin/Cargo.toml`
before inferring defaults from `clash-lib`.

### `Chimera_Server`

The most important capability anchors are:

- `chimera_server_lib/src/config/mod.rs`: protocol and stream-setting schema.
- `chimera_server_lib/src/config/server_config/`: validation and conversion into
  runtime configuration.
- `chimera_server_lib/src/beginning/`: socket/QUIC/XHTTP/gRPC transport entry
  points.
- `chimera_server_lib/src/handler/`: protocol handlers.
- `chimera_server_lib/Cargo.toml`: feature matrix; the current default is
  `full`.
- `chimera_server_app/tests/`: cross-implementation and matrix E2E coverage.

See [Server](./chimera_server.md) for mode-specific validation. For example,
REALITY `xver` must be zero, unlike fallback `xver` in VLESS and Trojan.

## Application and Control-Plane Matrix

| Component | Source-backed responsibility | What it does not own |
| --- | --- | --- |
| `Chimera` | Profile/runtime generation, core selection/update, foreground core lifecycle, service-mode IPC, desktop system integration | Remote proxy wire protocols themselves |
| `Chimera_Service` | Privileged service lifecycle, local IPC, start/stop/restart/status of the selected core, selected privileged network operations | Proxy protocol parsing/forwarding |
| `AChimera` | Android `VpnService`, profile lifecycle, config verification/download, TUN ownership, UniFFI bridge, controller-backed traffic/memory/connection views | A separate proxy protocol engine; forwarding is delegated to the embedded Rust core |

## Maintenance Rule

When implementation and documentation disagree, update the Wiki from this
order of evidence:

1. executable/runtime path,
2. integration or interoperability tests,
3. typed configuration and validation,
4. repository README or planning text.

A README claim must not override code that explicitly rejects a field or leaves
it parsed-only.
