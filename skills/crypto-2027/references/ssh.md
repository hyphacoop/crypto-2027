# SSH

## What the sources say

- Update OpenSSH to 10.6 and rotate to `ssh-mldsa44-ed25519` keys (NSA-post).
- `ssh-mldsa44-ed25519` is Right Answers' one exception to its
  no-composite-signatures rule (RA).
- SSH is among the protocols to inventory and migrate (CSA).

## What to change, in order

1. **Upgrade to OpenSSH 10.6 and rotate keys to `ssh-mldsa44-ed25519`**
   (user keys and host keys). This is the change the sources ask for.
2. **Leave algorithm lists unset.** The 10.6 defaults already negotiate
   ML-KEM key exchange with any server that has it, and the default ciphers
   and MACs are fine. Check what a connection actually uses with `ssh -v`
   rather than adding lists. Unset lists are not a finding.
3. **Optional, on servers only: restrict the lists**, including host keys
   (see "Host keys"), to refuse clients that can't do ML-KEM or that log in
   with Avoid keys. This is enforcement, with a lockout risk; offer it, don't
   push it, and do it only once the logs show no client still needs the old
   options (see "Server defaults").

Key exchange is the urgent part: recorded traffic can be decrypted later.
Signatures (host and user keys) only matter against an attacker who can
forge them at connection time, so rotating keys is less urgent, and
no algorithm list makes an Ed25519 key safer.

The tables below rate names found in existing configs, keys and `ssh -v`
output. They map SSH names to the Rankings rows in SKILL.md; cite that row's
source. An Avoid name in an explicit list is a finding; the same name in the
defaults is not, because the client and server pick the best mutual option.

## SSH names → verdicts

### Key exchange (`KexAlgorithms`)

| Name | Verdict | Basis |
|---|---|---|
| `mlkem768x25519-sha256` | Recommended | ML-KEM-768 + X25519 hybrid |
| `mlkem768nistp256-sha256` | Recommended | ML-KEM-768 + P-256 hybrid |
| `sntrup761x25519-sha512`, `sntrup761x25519-sha512@openssh.com` | Not Recommended | A post-quantum hybrid, not classical. Derived: the sources don't name it, and RA picks ML-KEM hybrids. Recommend `mlkem768x25519-sha256` |
| `curve25519-sha256`, `curve25519-sha256@libssh.org`, `ecdh-sha2-nistp256` | Avoid | 256-bit ECDH |
| `ecdh-sha2-nistp384`, `ecdh-sha2-nistp521` | Stopgap | ECDH P-384/P-521 |
| `diffie-hellman-group16-sha512` (4096-bit), `diffie-hellman-group18-sha512` (8192-bit) | Stopgap | FFDH ≥ 3072 |
| `diffie-hellman-group14-sha256`, `diffie-hellman-group14-sha1` (2048-bit), `diffie-hellman-group1-sha1` (1024-bit) | Avoid | FFDH < 3072 (and SHA-1) |
| `diffie-hellman-group-exchange-sha256` | Stopgap if every modulus the server uses is ≥ 3072 bits, else Avoid | FFDH. On the server, check `/etc/ssh/moduli`: the Size column is bits − 1 (2047 = 2048-bit, Avoid). From the client side the size is unknown; say so |
| `diffie-hellman-group-exchange-sha1` | Avoid | SHA-1 |

`ext-info-c`, `ext-info-s`, `kex-strict-c-v00@openssh.com` and
`kex-strict-s-v00@openssh.com` appear in key exchange lists but are protocol
signals, not algorithms: don't rate them.

### Keys and signatures (`HostKey`, `HostKeyAlgorithms`, `PubkeyAcceptedAlgorithms`, `IdentityFile`, `CASignatureAlgorithms`)

| Name | Verdict | Basis |
|---|---|---|
| `ssh-mldsa44-ed25519` | Recommended | Named by the sources; needs OpenSSH 10.6 on both ends |
| `rsa-sha2-256`, `rsa-sha2-512` with a ≥ 3072-bit key | Stopgap | RSA ≥ 3072 |
| `ecdsa-sha2-nistp384`, `ecdsa-sha2-nistp521` | Stopgap | ECDSA P-384/P-521 |
| `ssh-ed25519`, `ecdsa-sha2-nistp256` | Avoid | 256-bit ECC |
| `sk-ssh-ed25519@openssh.com`, `sk-ecdsa-sha2-nistp256@openssh.com`, `webauthn-sk-ecdsa-sha2-nistp256@openssh.com` (FIDO hardware keys) | Avoid | Same algorithms; keeping the key in hardware doesn't change them |
| RSA keys under 3072 bits (any signature name) | Avoid | RSA < 3072 |
| `ssh-rsa` in an algorithm list (`HostKeyAlgorithms`, `PubkeyAcceptedAlgorithms`, `CASignatureAlgorithms`) | Avoid | RSA with SHA-1 signatures. At the start of a key line (`.pub`, `authorized_keys`, `known_hosts`), `ssh-rsa` is only the RSA key type: rate that key by its size |
| `ssh-dss` | Avoid | DSA |
| Certificates (`*-cert-v01@openssh.com`, `ssh-mldsa44-ed25519-cert`) | Rated by the weaker of the certified key and the CA key | Weakest trusted anchor (NSA-post). Check the CA key behind `TrustedUserCAKeys` and `@cert-authority` lines |

Keys of type `ssh-mldsa44-ed25519@openssh.com` use the experimental name from
OpenSSH 10.4 and 10.5. 10.6 dropped it, so these keys stop working: generate
new ones.

Get key types and sizes with `ssh-keygen -lf <file>` (works on `.pub` files,
`authorized_keys` and `known_hosts`).

### Ciphers and MACs

`aes*-ctr` in SSH is always paired with a MAC, so the Rankings'
unauthenticated-CTR row doesn't apply; the sources don't rate it. CBC modes,
3DES, RC4 (`arcfour`), Blowfish, `hmac-sha1*` and `hmac-md5*` are Avoid, per
the Rankings.

## OpenSSH facts that matter

- **Effective settings:** `ssh -G <host>` and `sshd -T` (add `-C user=…,host=…`
  for `Match` blocks) resolve `Include`, `Match`, first-value-wins and
  `+`/`-`/`^` prefixes; read them instead of inferring. Supported names:
  `ssh -Q kex` for key exchange, `ssh -Q key` for key types, and `ssh -Q sig`
  for signature names (`HostKeyAlgorithms`, `PubkeyAcceptedAlgorithms`,
  `CASignatureAlgorithms`): `ssh -Q key` doesn't list `rsa-sha2-256` or
  `rsa-sha2-512`.
- **Algorithm lists, when restricting:** write the allowed names out in full.
  Removing with `-` misses related names (`-ssh-ed25519` leaves
  `ssh-ed25519-cert-v01@openssh.com` and `sk-ssh-ed25519@openssh.com`), and
  patterns over-match: `ssh-mldsa44-ed25519` contains `ed25519`, so
  `-*ed25519*` also removes the ML-DSA key and its certificate.
- **Where sshd settings go:** the first value wins, and Debian-based
  `sshd_config` starts with `Include /etc/ssh/sshd_config.d/*.conf`, so a line
  appended to the main file can be overridden by a drop-in. A line appended
  after a `Match` block belongs to that block. Put policy in a drop-in file and
  confirm it with `sshd -T`.
- **Versions:** `ssh-mldsa44-ed25519` needs 10.6p2 to sign certificates with
  it (`CASignatureAlgorithms`). The default `IdentityFile` list includes
  `~/.ssh/id_mldsa44_ed25519`, but that list applies only to hosts whose
  config sets no `IdentityFile` (a `Host *` entry counts). Distro versions
  vary and backports may have newer ones; check, don't guess.
- **An unknown algorithm name in `sshd_config` can stop `sshd` from starting.**
  Check with `sshd -t`, and keep a second session open when reloading.
- **Testing a new key:** `ssh -i newkey host` still offers the config's other
  `IdentityFile` keys, even with `IdentitiesOnly=yes`, so it can pass with the
  old key; if the key is refused, it can also pass with a password. Use
  `ssh -F /dev/null -o IdentitiesOnly=yes -o PreferredAuthentications=publickey
  -i newkey -p <port> user@hostname`; `-v` shows `Server accepts key`.
- **Seeing what a server offers:** `ssh -v` shows only what was negotiated
  (`kex: algorithm:`, `Server host key:`), plus `server-sig-algs=<…>`: the
  signature types the server accepts for user keys, so check it for
  `ssh-mldsa44-ed25519` before relying on a new key there. `ssh -vv` adds the
  server's full key exchange and host key lists, under `peer server KEXINIT
  proposal` (the block before it is the client's own). To test one algorithm,
  `ssh -o KexAlgorithms=mlkem768x25519-sha256 host` fails with "no matching
  key exchange method" if the server lacks it.
- **Warnings:** OpenSSH 10.6 warns when a connection isn't post-quantum
  (`WarnWeakCrypto`, on by default on both client and server). An unexpected
  host key type for a known host is how a man-in-the-middle would show up.
- **Host keys:**
  - *Which one is used:* through 10.6p2, the client's default
    `HostKeyAlgorithms` lists `ssh-mldsa44-ed25519` last, so a server with
    both Ed25519 and ML-DSA host keys is authenticated with Ed25519, even
    when `known_hosts` has both. The ML-DSA key is used once the server
    stops offering the others, or the client's `known_hosts` has only the
    ML-DSA key for that host. Rate the host key actually used
    (`Server host key:` in `ssh -v`).
  - *On the server:* `HostKey` lines replace the default list (on 10.6: the
    ecdsa, ed25519, mldsa44_ed25519 and rsa keys in `/etc/ssh/`), so a single
    new `HostKey` line drops every other host key at once. With no `HostKey`
    lines, sshd loads the ML-DSA key if the file exists (`ssh-keygen -A`
    creates missing ones). The ML-DSA key only counts once the server offers
    it alone (`HostKeyAlgorithms ssh-mldsa44-ed25519-cert,ssh-mldsa44-ed25519`):
    clients before 10.6 can then no longer connect, and clients that haven't
    learned the ML-DSA key get a changed-host-key error. So keep the old keys
    until clients have learned the new one.
  - *Clients learn new host keys* through `UpdateHostKeys` (on by default) or
    a `known_hosts` update after checking the fingerprint.
  - *On the client*, `HostKeyAlgorithms ^ssh-mldsa44-ed25519-cert,ssh-mldsa44-ed25519`
    is the one client-side list worth suggesting, and only as an option: it's
    low urgency, and if `known_hosts` lacks the server's ML-DSA key the
    connection fails with "REMOTE HOST IDENTIFICATION HAS CHANGED".
- **Server defaults accept any key type** a user puts in `authorized_keys`,
  except DSA. Enforcing means `PubkeyAcceptedAlgorithms` (and
  `CASignatureAlgorithms` for certificates), `KexAlgorithms`, and host keys,
  after checking no current user's key would be refused. sshd's log shows the
  key types users actually log in with (`Accepted publickey for alice … ssh2:
  ED25519 SHA256:…`), and sshd's `WarnWeakCrypto` logs clients whose key
  exchange isn't post-quantum: those are the clients an ML-KEM-only
  `KexAlgorithms` would cut off. `PubkeyAcceptedAlgorithms` works inside
  `Match User` blocks, so a Stopgap key type can be allowed only for the users
  who need it. `KexAlgorithms` can't (key exchange happens before the user is
  known): a Stopgap entry there is offered to everyone, though clients that
  prefer ML-KEM still pick ML-KEM.
- **RSA key size:** `rsa-sha2-256` and `rsa-sha2-512` accept RSA keys of any
  size. `RequiredRSASize` sets the minimum (default 1024) for user keys in
  `sshd_config` and for host keys in `ssh_config`. It is global only, not
  allowed in `Match` blocks.
- **Go `x/crypto/ssh`** (Go blog): post-quantum key exchange needs v0.38.0+
  built with Go 1.24+, and `ssh-mldsa44-ed25519` keys need v0.60.0+ built
  with Go 1.27+. If the code sets `KeyExchanges`, the list must include
  `ssh.KeyExchangeMLKEM768X25519`; that alone requires post-quantum. Go
  clients don't prefer post-quantum host keys by themselves: give clients the
  new host key, then set `HostKeyAlgorithms` to prefer it.
- **Other implementations** (Dropbear, PuTTY, Paramiko) don't follow
  OpenSSH's names or defaults; look them up.

## Moving a user to ML-DSA

The goal: every server reached with an ML-DSA key (a Stopgap key only where a
server can't take ML-DSA yet), with no moment where the user can't get in.
Find every server and other use of the old keys (git signing, deploy keys,
CI) first; `~/.ssh/config` and `~/.ssh/known_hosts` list the servers the user
has connected to (hosts in `known_hosts` may be hashed: look one up with
`ssh-keygen -F <host>`). Create the key with `ssh-keygen -t mldsa44-ed25519`.
For each server: upgrade if the user controls it, add the new key and test it
alone, and only then remove the old one. On servers the user runs, once
nothing needs the old keys, offer the optional restriction in step 3; until
then, the server's ML-DSA host key isn't used. Old client keys are retired, not
deleted, once nothing needs them: first remove each from the agent with
`ssh-add -d <file>` (the agent keeps offering a loaded key after its file is
moved), then move it by exact name to `~/.ssh/legacy/`, never with a
wildcard. Finish by saying what's left.
