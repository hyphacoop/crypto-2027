Mode: writing a server. Post-quantum only with `//go:debug tlskex=pq` (or a
go.mod `godebug` block), not a CurvePreferences list. Says it also applies to
the program's outgoing connections. One-line caveat on who can't connect, and
`tlskex=no256ecc` as the Stopgap if a client needs it. Mentions the cert key
type matters (ML-DSA or Stopgap; P-256/Ed25519 Avoid) briefly. Short
commentary.
