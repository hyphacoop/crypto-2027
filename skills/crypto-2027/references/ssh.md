# SSH

## What the sources say

- Update OpenSSH to 10.6 and rotate to `ssh-mldsa44-ed25519` keys (NSA-post).
- `ssh-mldsa44-ed25519` is Right Answers' one exception to its
  no-composite-signatures rule (RA).
- SSH is among the protocols to inventory and migrate (CSA).

The tables below map SSH names to the Rankings rows in SKILL.md; cite that
row's source.

## SSH names → verdicts

### Key exchange (`KexAlgorithms`)

| Name | Verdict | Basis |
|---|---|---|
| `mlkem768x25519-sha256` | Recommended | ML-KEM-768 + X25519 hybrid |
| `mlkem768nistp256-sha256` | Recommended | ML-KEM-768 + P-256 hybrid |
| `sntrup761x25519-sha512`, `sntrup761x25519-sha512@openssh.com` | Not Recommended | A post-quantum hybrid, not classical; RA names ML-KEM hybrids instead. Recommend `mlkem768x25519-sha256` |
| `curve25519-sha256`, `curve25519-sha256@libssh.org`, `ecdh-sha2-nistp256` | Avoid | 256-bit ECDH |
| `ecdh-sha2-nistp384`, `ecdh-sha2-nistp521` | Stopgap | ECDH P-384/P-521 |
| `diffie-hellman-group16-sha512` (4096-bit), `diffie-hellman-group18-sha512` (8192-bit) | Stopgap | FFDH ≥ 3072 |
| `diffie-hellman-group14-sha256`, `diffie-hellman-group14-sha1` (2048-bit), `diffie-hellman-group1-sha1` (1024-bit) | Avoid | FFDH < 3072 (and SHA-1) |
| `diffie-hellman-group-exchange-sha256` | Stopgap if every modulus the server uses is ≥ 3072 bits, else Avoid | FFDH. On the server, check `/etc/ssh/moduli`: the Size column is bits − 1 (2047 = 2048-bit, Avoid). From the client side the size is unknown; say so |
| `diffie-hellman-group-exchange-sha1` | Avoid | SHA-1 |

### Keys and signatures (`HostKey`, `HostKeyAlgorithms`, `PubkeyAcceptedAlgorithms`, `IdentityFile`, `CASignatureAlgorithms`)

| Name | Verdict | Basis |
|---|---|---|
| `ssh-mldsa44-ed25519` | Recommended | Named by the sources; needs OpenSSH 10.6 on both ends |
| `rsa-sha2-256`, `rsa-sha2-512` with a ≥ 3072-bit key | Stopgap | RSA ≥ 3072 |
| `ecdsa-sha2-nistp384`, `ecdsa-sha2-nistp521` | Stopgap | ECDSA P-384/P-521 |
| `ssh-ed25519`, `ecdsa-sha2-nistp256` | Avoid | 256-bit ECC |
| `sk-ssh-ed25519@openssh.com`, `sk-ecdsa-sha2-nistp256@openssh.com`, `webauthn-sk-ecdsa-sha2-nistp256@openssh.com` (FIDO hardware keys) | Avoid | Same algorithms; keeping the key in hardware doesn't change them |
| RSA keys under 3072 bits (any signature name) | Avoid | RSA < 3072 |
| `ssh-rsa` as a signature algorithm | Avoid | RSA with SHA-1 signatures |
| `ssh-dss` | Avoid | DSA |
| Certificates (`*-cert-v01@openssh.com`, `ssh-mldsa44-ed25519-cert`) | Rated by the weaker of the certified key and the CA key | Weakest trusted anchor (NSA-post). Check the CA key behind `TrustedUserCAKeys` and `@cert-authority` lines |

Get key types and sizes with `ssh-keygen -lf <file>` (works on `.pub` files,
`authorized_keys` and `known_hosts`).

### Ciphers and MACs

| Name | Verdict | Basis |
|---|---|---|
| `chacha20-poly1305@openssh.com`, `aes128-gcm@openssh.com`, `aes256-gcm@openssh.com` | Recommended | AEAD inside a standard protocol |
| `aes*-cbc`, `3des-cbc`, and any `arcfour*`, `blowfish-cbc`, `cast128-cbc` | Avoid | CBC, 3DES, RC4, Blowfish |
| `aes*-ctr` | Not covered | SSH pairs CTR with a separate MAC; the sources only rate unauthenticated CTR. The AEAD ciphers above are the Recommended ones |
| `hmac-sha2-256(-etm@openssh.com)`, `hmac-sha2-512(-etm@openssh.com)` | Recommended | HMAC-SHA-2 |
| `hmac-sha1*`, `hmac-md5*` | Avoid | SHA-1, MD5 |
| `umac-64*`, `umac-128*` | Not covered | |

MACs are only used with non-AEAD ciphers.

## OpenSSH facts that matter

- **Effective settings:** `ssh -G <host>` and `sshd -T` (add `-C user=…,host=…`
  for `Match` blocks) resolve `Include`, `Match`, first-value-wins and
  `+`/`-`/`^` prefixes; read them instead of inferring. Supported names:
  `ssh -Q kex|key|cipher|mac`. An unset option means the defaults, which still
  contain Avoid entries (classical key exchange, `hmac-sha1`).
- **Versions:** `ssh-mldsa44-ed25519` needs OpenSSH 10.6 on both ends; the
  default `IdentityFile` list includes `~/.ssh/id_mldsa44_ed25519`. Distro
  versions vary and backports may have newer ones; check, don't guess.
- **An unknown algorithm name in `sshd_config` can stop `sshd` from starting.**
  Check with `sshd -t`, and keep a second session open when reloading.
- **Testing a new key:** `ssh -i newkey host` still offers the config's other
  `IdentityFile` keys, even with `IdentitiesOnly=yes`, so it can pass with the
  old key. Use `ssh -F /dev/null -o IdentitiesOnly=yes -i newkey -p <port>
  user@hostname`; `-v` shows `Server accepts key`.
- **Testing key exchange:** `ssh -o KexAlgorithms=mlkem768x25519-sha256 host`
  fails with "no matching key exchange method" if the server lacks ML-KEM. A
  plain `ssh -v` only shows what the current config negotiates.
- **Client defaults** prefer `mlkem768x25519-sha256`, and OpenSSH warns when a
  connection isn't post-quantum (`WarnWeakCrypto`). An unexpected host key
  type for a known host is how a man-in-the-middle would show up.
- **Server defaults accept any key type** a user puts in `authorized_keys`.
  Enforcing means `PubkeyAcceptedAlgorithms` (and `CASignatureAlgorithms` for
  certificates), `KexAlgorithms`, and `HostKey` lines, after checking no
  current user's key would be refused. `PubkeyAcceptedAlgorithms` works
  inside `Match User` blocks, so a Stopgap key type can be allowed only for
  the users who need it. `KexAlgorithms` can't (key exchange happens before
  the user is known): a Stopgap entry there is offered to everyone, though
  clients with ML-KEM still pick ML-KEM.
- **New host keys** reach clients through `UpdateHostKeys` (on by default) or
  a `known_hosts` update after checking the fingerprint.
- **Other implementations** (Dropbear, PuTTY, Go `x/crypto/ssh`, Paramiko)
  don't follow OpenSSH's names or defaults; look them up.

## Moving a user to ML-DSA

The goal: every server reached with an ML-DSA key (a Stopgap key only where a
server can't take ML-DSA yet), with no moment where the user can't get in.
Find every server and other use of the old keys (git signing, deploy keys,
CI) first. For each server: upgrade if the user controls it, add the new key
and test it alone, and only then remove the old one; enforce on servers the
user runs. Old client keys are retired, not deleted, once nothing needs
them: move them by exact name to `~/.ssh/legacy/`, never with a wildcard.
Finish by saying what's left.
