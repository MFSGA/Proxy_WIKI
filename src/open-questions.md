# Open Questions

This page tracks unresolved, source-verified documentation or implementation
gaps. Remove an item when the source or tests answer it; do not keep historical
TODOs merely because they once appeared in an older Wiki revision.

## Decisions for the Maintainer

- Which published Desktop and service versions should the IPC reference target?
  Desktop resolves `chimera-ipc` from its runtime submodule; the sibling service
  checkout is not evidence of the version installed alongside a release.
- Which Server revision should be the release baseline? The inspected working
  tree contains local changes. In particular, confirm whether the documented
  HTTPUpgrade buffered-byte behavior and TunMulti handling apply to the
  distributed binary. See [source snapshot](./implementation-status.md).
- Which exact Xray build and test logs should anchor the interoperability
  tables? Test names identify scenarios, not successful runs against a specific
  release. Keep these claims separate until the artifacts are identified.

## Cross-Project Compatibility

- Add and maintain a generated or semi-generated compatibility matrix that can
  be checked against `Chimera_Client` and `Chimera_Server` source changes.
- Record the exact build artifact/features used for interoperability tests, not
  only the repository commit.
- Expand interoperability evidence beyond the current REALITY/Vision, XHTTP,
  gRPC, SOCKS, and selected Xray/client test paths.
- Define a stable policy for how long an audited source snapshot remains
  “current” before the Wiki requires a re-audit.

## Chimera Desktop

- Which installed core versions should be covered by a live change matrix?
  [Runtime classification](./chimera/runtime_config.md) describes the manager's
  decision, not whether a particular installed executable accepts a patch.

## Chimera_Service

- Which installers and operating systems should be tested for service access?
  [Controller permissions](./chimera/service-mode.md) describe code paths,
  not the group membership, SID grants or ownership on an installed machine.
- Should a Desktop paired with a service lacking V2 require an upgrade or
  remain supported through a legacy path? The standalone route list does not
  establish the project's compatibility policy.

## AChimera

- Document the exact Android route, DNS-server, MTU, IPv4/IPv6, and application
  include/exclude behavior configured by `TunService`.
- Record which `Chimera_Client` Cargo features are built into the Android native
  artifact so Android protocol availability can be stated precisely.
- Add an end-to-end Android test plan covering VPN permission, TUN setup,
  `protect(fd)`, DNS, profile validation, and one remote proxy path.
- Document controller polling intervals/backoff and behavior when the embedded
  core exits while the Android service remains alive.

## Chimera_Client

- Keep the AnyTLS `Parsed-only` field list synchronized with the Client config
  struct when compatibility fields are added or become active runtime behavior.
- Add a feature/build matrix to release documentation so users can determine
  whether `anytls`, `shadowsocks`, `trojan`, `hysteria`, and `ws` are compiled
  into a distributed binary.
- Which distributed Client binaries should the reload examples target? Record
  the executable version and build flags before treating source tests as
  release acceptance evidence.

## Chimera_Server

- Add per-protocol implementation pages that map configuration fields to
  `ServerConfig` validation, listener/transport selection, and handler code.
- Convert explicit `not supported yet` builder/runtime errors into a maintained
  compatibility table and tests so documentation cannot silently drift.
- Expand XHTTP documentation with the exact list of accepted and rejected Xray
  fields, distinguishing inbound validation from outbound downlink selection.
- Document VLESS Vision direct-mode limitations and the conditions exercised by
  the existing REALITY/Vision E2E matrix.

## Protocol and Transport Reference

- Pin the upstream AnyTLS and Shadowsocks specification/version references used
  for interoperability claims when the corresponding upstream protocols change.
- Add cross-links from each protocol page to its Client/Server implementation
  status and interoperability tests.
