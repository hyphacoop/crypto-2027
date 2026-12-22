# Identifiers → rankings rows

Names as they appear in code and config, mapped to rows in the Rankings in SKILL.md. This
map is derived from the rankings, not quoted from the sources: cite the
rankings row's source, not this file. Facts about Go's behaviour are from the
Go blog: cite it for those. SSH names are in `ssh.md`.

- JWT/JOSE `alg`: `HS256/384/512` = HMAC (Recommended); `RS256`/`PS256` = RSA,
  check the key size (Stopgap if ≥ 3072, Avoid if 2048); `ES256` = ECDSA P-256
  (Avoid); `ES384` = P-384 (Stopgap); `EdDSA`/`Ed25519` (Avoid); `none` (Avoid).
- JWE `alg`: `RSA-OAEP*` (Avoid); `ECDH-ES*` on P-256 or X25519 (Avoid); on
  P-384 (Stopgap).
- TLS groups: `X25519MLKEM768`, `SecP256r1MLKEM768`, `SecP384r1MLKEM1024`
  (Recommended); `x25519`, `secp256r1`/`prime256v1` (Avoid); `secp384r1`
  (Stopgap).
- IPsec/IKE: ML-KEM groups (Recommended); 19 (P-256, Avoid); 20 (P-384,
  Stopgap); 22–24 (Avoid, named by CSA).
- Go: `crypto/mlkem`, `crypto/mldsa` (Recommended); `tls.X25519MLKEM768` in
  `CurvePreferences` (Recommended); `crypto/ecdh.X25519()`/`P256()` alone
  (Avoid); `crypto/ed25519`, `ecdsa` with `elliptic.P256()` (Avoid);
  `math/rand` for secrets (Avoid); `crypto/des`, `crypto/rc4`, `crypto/md5`,
  `crypto/sha1` (see their rows).
- Go `crypto/tls` defaults (Go blog). Go 1.24+ prefers X25519MLKEM768 but also
  offers X25519 and P-256 (Avoid entries). From Go 1.26.12, 1.27.5 and 1.28,
  TLS 1.3 clients send only X25519MLKEM768 and P-384 key shares, and clients
  and TLS 1.3 servers prefer P-384/P-521 over X25519/P-256. X25519 and P-256
  are still accepted: a TLS 1.3 server takes a client's X25519 share without
  asking for P-384, and a TLS 1.2 server follows the client's order. So the
  defaults still allow Avoid key exchange, whatever the TLS version.
  A `CurvePreferences` list is used as written: one without X25519MLKEM768
  (common in code from before Go 1.24) has no post-quantum, and any list
  misses later default changes. A `go.mod` `go` line older than 1.24 also
  turns ML-KEM off.
- Go GODEBUG settings (Go blog; set with `//go:debug` in package main or a
  `godebug` block in `go.mod`, which take effect without touching
  `tls.Config`). Each applies to every connection the program makes:
  `tlskex=pq` (requires TLS 1.3 and post-quantum key exchange: Recommended);
  `tlskex=no256ecc` (no plain X25519/P-256 key exchange: Stopgap, the Go
  blog recommends it now); `tlsauth=pq` (ML-DSA keys only in the whole
  verified chain, Go 1.27+: Recommended); `tlsauth=no256ecc` (rejects P-256
  and Ed25519 keys: Stopgap); `tlsdemote256ecc=0` (restores the older
  preference for X25519/P-256: Avoid).
- Go programs, by role. These settings raise the floor without replacing Go's
  list, so use them instead of `CurvePreferences`. Because they cover the whole
  program, a server's own outgoing connections (APIs it calls) get the same
  floor: say so.
  - Client: include `//go:debug tlskex=no256ecc`, which the Go blog
    recommends now. Servers that offer neither post-quantum nor P-384/P-521
    will fail; the rest get post-quantum, or P-384 as a Stopgap.
  - New server: `tlskex=pq`. Clients without post-quantum key exchange or
    TLS 1.3 can't connect.
  - Server whose clients need a Stopgap: `tlskex=no256ecc`.
- Go `golang.org/x/crypto/ssh`: v0.38.0+ with Go 1.24+ prefers
  `mlkem768x25519-sha256`; v0.62.0+ prefers post-quantum, P-384, P-521 and
  3072+ bit DH over `curve25519-sha256` and `ecdh-sha2-nistp256`, which it
  still accepts. `KeyExchanges: []string{ssh.KeyExchangeMLKEM768X25519}`
  requires post-quantum. v0.60.0+ with Go 1.27+ supports
  `ssh-mldsa44-ed25519` keys (`ssh.md`).
- libsodium: `crypto_box*`, `crypto_kx*`, `crypto_sign*` are X25519/Ed25519
  (Avoid); `crypto_secretbox` (XSalsa20-Poly1305) is Not Recommended (RA
  prefers XChaCha20-Poly1305 or XAES-256-GCM);
  `crypto_aead_xchacha20poly1305_ietf` (Recommended); `crypto_pwhash` Argon2id
  (Recommended).
- WebCrypto: `ECDSA` P-256, `Ed25519`, `X25519`, `ECDH` P-256 (Avoid);
  `RSA-OAEP` (Avoid); `AES-CBC`/`AES-CTR` without a MAC (Avoid).
