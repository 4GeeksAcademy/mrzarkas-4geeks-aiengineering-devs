# Local RAG TLS configuration

`ca.pem` is a local, Git-ignored public CA bundle, never an image asset or
knowledge document. For this educational environment it was copied from
the native macOS trust stores: 151 built-in roots plus seven system and one
user certificate with an explicit default TrustRoot entry. Python and
container stores lacked the network proxy's CA. Explicit HTTPS and hostname
verification with this exported bundle returned HTTP 200 for public service
documentation. No peer certificate was trusted merely because it was presented.

`RAG_TLS_CA_FILE` selects the native file; `RAG_CONTAINER_TLS_CA_FILE` selects
its read-only mount `/run/healthcore-rag/ca.pem`. These are transport settings,
not model or credential selectors. TLS and hostname verification remain active.
On a network with ordinary public certificates, leave both unset to use system
trust. Never add an unverified peer certificate, disable verification, commit
private keys or treat this as healthcare compliance certification.

[Español](README.es.md).
