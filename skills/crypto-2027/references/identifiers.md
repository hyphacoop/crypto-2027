# Identifiers → rankings rows

Names as they appear in code and config, mapped to rows in the Rankings in SKILL.md. This
map is derived from the rankings, not quoted from the sources: cite the
rankings row's source, not this file. SSH names are in `ssh.md`.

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
  `crypto/sha1` (see their rows). Go 1.24+ default TLS groups prefer
  X25519MLKEM768 but also offer X25519 and P-256 (Avoid entries).
- libsodium: `crypto_box*`, `crypto_kx*`, `crypto_sign*` are X25519/Ed25519
  (Avoid); `crypto_secretbox` (XSalsa20-Poly1305) is Not Recommended (RA
  prefers XChaCha20-Poly1305 or XAES-256-GCM);
  `crypto_aead_xchacha20poly1305_ietf` (Recommended); `crypto_pwhash` Argon2id
  (Recommended).
- WebCrypto: `ECDSA` P-256, `Ed25519`, `X25519`, `ECDH` P-256 (Avoid);
  `RSA-OAEP` (Avoid); `AES-CBC`/`AES-CTR` without a MAC (Avoid).
