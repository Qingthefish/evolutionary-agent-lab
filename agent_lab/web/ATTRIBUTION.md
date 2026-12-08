# Local browser client provenance and boundary

HelloWorld2333666 authored the optional Open WebUI adapter in
[PR #102](https://github.com/Qingthefish/evolutionary-agent-lab/pull/102),
head 61b80d61f8acc71b27a59ab6b791dff502e0e9c0. Eight SVG icons under
static/icons are exact copies from that branch. Its status cards, explicit
operator decisions and next-step presentation informed this client.

The stdlib HTTP service, typed endpoints, upload flow, browser forms and safe
DOM renderer here are Qingthefish's owner-requested Codex-assisted integration.
The separate Open WebUI application, database/permission changes, dependencies,
branding and chat-model protocol are not bundled. Do not attribute this new
client to the teammate or represent this adaptation as independent team review.

The browser calls existing business services. It is not a terminal bridge or
an arbitrary host-file/shell interface. It trusts one local OS operator; it is
not safe to expose as a remote multi-user server. Host validation, same-origin
POSTs, an in-memory CSRF token and separate process-specific access key, no CORS, a restrictive CSP and text-only model
content rendering guard the local browser boundary. Actual task ownership,
permission, approval consumption, execution isolation and acceptance remain
enforced by the existing backend.

The access key enters through the launcher URL fragment, is retained only in
sessionStorage for the exact origin and is removed from the address bar. API
requests require both the key and CSRF token. Export links use separate random
128-bit read capabilities for a generated ZIP, not the global API key.
