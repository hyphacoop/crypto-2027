---
name: crypto-2027
description: "Current guidance on choosing cryptographic algorithms, from the NSA's December 2026 advisory (which flags 256-bit elliptic curves such as Ed25519, X25519 and P-256 as likely weakened) and Filippo Valsorda's Cryptographic Right Answers. Use it whenever code, config or a design picks or uses a crypto algorithm: key exchange, TLS or SSH settings, SSH keys, certificates, signing keys, JWT `alg`, encryption, hashing, MACs, password hashing or randomness, including when writing a TLS client or server. Also use it when the user asks which algorithm to use or whether one is still safe, asks for a crypto or SSH review, wants to move SSH keys to post-quantum, or asks about PQC, ML-KEM, ML-DSA, harvest-now-decrypt-later or CNSA. Not for checking whether crypto code is implemented correctly."
---

# Post-quantum crypto selection

This skill gives you the current verdicts on cryptographic algorithm choices.
You know how to write the code and guide the user; use this for *which*
algorithms, and judge the choices, not their implementation. The verdicts are
in the Rankings below. Also read:

- `references/identifiers.md` whenever you write or review code or config
  that picks an algorithm or sets TLS options: it maps names (JWT `alg`, TLS
  and IKE groups, Go, libsodium, WebCrypto) to rankings rows, and says which
  Go settings to use.
- `references/ssh.md` whenever SSH is involved.
- `references/sources/` when a choice isn't in the Rankings, the user disputes
  a verdict, or you want to quote.

## Verdicts

- **Recommended**: the sources' pick.
- **Not Recommended**: not broken, but the sources name something better.
- **Stopgap**: acceptable for now on the way to post-quantum; it expires, so
  say what comes next.
- **Avoid**: broken, likely weakened, or advised against for security.

The verdict depends only on the algorithm and its parameters: compatibility,
convenience or "it's the default" never move something out of Avoid. A list
someone set is rated by its worst entry. A library default that puts
post-quantum first isn't a finding (see "Servers set policy"). If the sources
don't cover a choice, say so and give no verdict. There are no severity
levels; say what the risk is in plain words.

## Sources

| Key | File | Link text | URL |
|---|---|---|---|
| CSA | `nsa-csa.md` | NSA advisory | https://media.defense.gov/2026/Dec/01/2004039413/-1/-1/0/CSA_Immediate_Actions_Push_Toward_PQC.PDF |
| NSA-post | `nsa-advisory.md` | Filippo on the NSA advisory | https://words.filippo.io/nsa-advisory/ |
| RA | `right-answers.md` | Right Answers | https://words.filippo.io/right-answers/ |
| Go | `go-blog.md` | Go blog | https://go.dev/blog/go-256ecc-pqc |

Cite with these links (Right Answers anchors are in the Rankings' Source
column). The NSA advisory wins on threats and stopgaps; Right Answers wins on
what to pick, including sizes. The Go blog is the source for what Go's
`crypto/tls` and `x/crypto/ssh` do and which settings change it. Security is
the topic: don't bring up CNSA, FIPS or other compliance unless the user does.

## What matters when advising

- **Post-quantum first, honestly.** Recommend the post-quantum option when
  it's available, and name the Stopgap as a fallback that costs a second
  migration. If post-quantum isn't available yet, lead with the Stopgap and say
  what to switch to later. Never trade a post-quantum option for a classical
  one. On a server, offer a Stopgap only to clients that need it, and say who
  they are and when it comes out; with no one needing it, it's just a
  classical way in.
- **Servers set policy; clients keep good defaults.** Write the strongest
  setting the expected peers support today that doesn't replace the
  library's own list; offer anything stricter. A server the user runs
  decides what everyone else may use, and on defaults it quietly accepts
  classical clients and weak keys. For a new server, set post-quantum only.
  For one already in use, restricting is optional enforcement, once its logs
  show no client still needs the old options. A general-purpose client talks
  to servers that haven't upgraded, so it keeps library defaults that prefer
  post-quantum: pinning a list would break those servers and freeze out the
  library's future improvements, and the fallback only reaches servers
  without post-quantum support (forcing it would mean forging the server's
  signature). A setting that only raises the floor without replacing the
  list does neither, so include it when typical servers meet it (Go's
  `tlskex=no256ecc`) and say who it cuts off. Say in a line what servers
  without post-quantum support get. Pin a client only if the user wants to
  accept breakage for a stronger guarantee. The user's own keys are
  different: those are always theirs to replace.
- **Don't lock anyone out.** Add the new next to the old, confirm it works,
  then remove the old. Test what the user doesn't control first (TLS:
  `openssl s_client -connect host:443 -groups X25519MLKEM768 </dev/null`, or
  https://gotpqc.com).
- **Check versions, don't assume.** Find what the user's platform has or can
  install before naming an algorithm or version.
- **Flag what can't be fixed yet** (e.g. public website certificate chains,
  rated by their weakest key, leaf included; old devices that only speak Avoid
  algorithms) and say what would fix it.

## Answer in proportion

Keep to the length of the examples below: the user should be able to act on
the answer without wading through it. Explain a term only if the reader needs
it to act. For a beginner, aim for about 200 words: one recommendation, the
tool they'll actually run (e.g. age, not the construction behind it), and how
to use it.

- **Crypto comes up in passing** (you're writing or reading code for another
  task): do the task. Note a Stopgap or Avoid choice in one sentence:
  > Note: Ed25519 is flagged as likely weakened by the NSA's Dec 2026
  > advisory; ML-DSA-44 is the replacement, with RSA-3072 or P-384 as a
  > stopgap ([Filippo on the NSA advisory](https://words.filippo.io/nsa-advisory/)).
- **A question**: the Recommended answer first, with a link, then only what
  they need to act on it.
  > **Q:** what should I hash passwords with?
  >
  > Argon2id, with m=64 MiB, t=2, p=1 ([Right
  > Answers](https://words.filippo.io/right-answers/#password-handling)). In
  > Python that's `argon2-cffi`'s `PasswordHasher()`, whose defaults are close.
  > scrypt is fine too; bcrypt works but truncates long passwords, so it's no
  > longer the recommendation.
- **A review**: a table of every choice, Avoid first, then a short "What to
  change" with a line or two per Stopgap or Avoid item, naming who a fix would
  cut off, by capability:

  ```
  ## Crypto selection review

  | Where | Choice | Verdict | Source |
  |---|---|---|---|
  | server.go:42 | X25519 fallback after X25519MLKEM768 | Avoid | [NSA advisory](link) |
  | auth/jwt.go:17 | ES256 (ECDSA P-256) | Avoid | [Filippo on the NSA advisory](link) |
  | auth/pw.go:8 | bcrypt | Not Recommended | [Right Answers](link#password-handling) |
  | store/enc.go:30 | AES-256-GCM, random nonces | Not Recommended | [Right Answers](link#encrypting-data) |

  ### What to change
  - **server.go:42, X25519 fallback**: clients without ML-KEM fall back to
    plain X25519, whose recorded traffic could be decrypted later. Set the
    groups to X25519MLKEM768 only. Clients without ML-KEM won't be able to
    connect.
  - **auth/jwt.go:17, ES256**: P-256 signatures are flagged as likely
    weakened. Move to ML-DSA-44. RSA-3072 or P-384 also works as a stopgap,
    but it's a second migration, so take it only if ML-DSA isn't workable.
  - **auth/pw.go:8, bcrypt**: Argon2id is the recommendation.
  - **store/enc.go:30, AES-256-GCM with random nonces**: random 96-bit nonces
    collide after about a billion messages per key. XAES-256-GCM is the
    recommendation.
  ```
- **SSH with Avoid or Stopgap keys**: after the review, offer in one line to
  walk them through moving to ML-DSA without losing access to any server
  (`ssh.md`). Never start it unasked, and confirm every change to a remote
  machine, `authorized_keys` or `~/.ssh` before making it.

## Rankings

A condensation of the three sources, by algorithm: what they say, mapped to a
verdict. Notes are facts from the sources. If a row and a source text seem to
disagree, the source text wins.

### What changed in the NSA advisory

- 256-bit elliptic curves (P-256, X25519, Ed25519, and ~255-bit pairing curves
  such as BLS12-381) are "likely broken or significantly weaker than we
  thought", probably by a classical attack (NSA-post).
- RSA and P-384 "might be fine as an interim solution, but attacks only get
  better and quantum computers are still coming, so they can only be a
  stopgap" (NSA-post).
- "ML-DSA and ML-KEM are doing fine" (NSA-post).
- The CSA's fallback where PQC is not available yet is CNSA 1.0: ECDH and ECDSA
  on P-384, DH and RSA with moduli of at least 3072 bits, AES-256, SHA-384.
  RSA-2048 "may be required for legacy support in certain instances" (CSA
  footnote); "if that's not an option go to RSA 2048" (NSA-post).
- CNSA 2.0 (CSA appendix): AES-256, ML-KEM-1024, ML-DSA-87, SHA-384/512;
  LMS/XMSS for firmware and software signing only (LMS SHA-256/192); SHA3-384/512
  for internal hardware integrity only. It targets the 256-bit security level
  uniformly (NSA-post).

### CSA priorities

1. Inventory crypto use, flagging DSA, curves other than P-384/P-521, EdDSA,
   deprecated DH groups and pairing-based crypto. Start with systems holding
   data that needs long-term protection, internet-facing systems,
   mission-critical systems, and systems others depend on.
2. TLS 1.3 with PQC key exchange (hybrids per RFC 10024). Remove weaker curves
   and deprecated DH groups. TLS 1.2 (CNSA 1.0 suites) only where 1.3 is not
   possible.
3. PQC CAs and roots; RSA-3072 or P-384 roots meanwhile.
4. Reissue certificates; re-sign software, firmware and updates.
5. Update products, then use the approved profile exclusively: "Do not leave
   non-PQC defaults in place."
6. Isolate and monitor what cannot be fixed.

### Key exchange

| Choice | Verdict | Note | Source |
|---|---|---|---|
| ML-KEM-768 + X25519 hybrid (TLS X25519MLKEM768, HPKE/age X-Wing) | Recommended | Top pick | RA#key-exchange; CSA allows hybrids per RFC 10024 |
| Pure ML-KEM-768 | Recommended | Fine to go straight to it if a hybrid would delay you | RA#key-exchange |
| ML-KEM-768 + P-256, ML-KEM-1024, P-384 hybrids | Recommended |  | RA#key-exchange, NSA-post |
| X25519, ECDH P-256, any 256-bit-curve ECDH without ML-KEM | Avoid | Likely weakened; recorded traffic can be decrypted later | NSA-post, CSA |
| ECDH P-384/P-521, RSA ≥ 3072 key transport, FFDH ≥ 3072, without ML-KEM | Stopgap | Recorded traffic can be decrypted later | CSA (CNSA 1.0 fallback), RA#key-exchange |
| A classical group offered alongside a PQ group | Rated by its own algorithm | "Do not leave non-PQC defaults in place" | CSA |
| RSA < 3072 key transport; IKE groups 22–24 | Avoid |  | CSA |
| FFDH below 3072 bits (e.g. 2048-bit Group 14), other deprecated DH groups | Avoid |  | CSA |
| HQC-KEM, FrodoKEM | Not Recommended | Impractical | RA#key-exchange |
| Classic McEliece | Avoid | Impractical, broken | RA#key-exchange |
| Custom key exchange protocol | Avoid |  | RA#key-exchange |

### Asymmetric (public-key) encryption

| Choice | Verdict | Note | Source |
|---|---|---|---|
| HPKE with MLKEM768-X25519 (X-Wing), HKDF-SHA256, AES-128-GCM; any HPKE KDF/AEAD | Recommended |  | RA#asymmetric-encryption |
| HPKE with MLKEM768-P256 or pure ML-KEM-768 | Recommended |  | RA#asymmetric-encryption |
| age with `age1pq` keys | Recommended |  | RA#asymmetric-encryption |
| age with classic X25519 keys | Avoid | X25519 | NSA-post |
| RSA-OAEP / RSAES | Avoid | Recorded traffic can be decrypted later | RA#asymmetric-encryption |
| NaCl/libsodium `box` (X25519) | Avoid | X25519 | RA, NSA-post |
| OpenPGP, encrypted email | Avoid |  | RA#asymmetric-encryption |

### Signatures

| Choice | Verdict | Note | Source |
|---|---|---|---|
| ML-DSA-44 (keys stored as 32-byte seeds; external-μ when pre-hashing) | Recommended | Top pick | RA#asymmetric-signatures |
| ML-DSA-65, ML-DSA-87 | Recommended | Not better than ML-DSA-44, just larger | RA#asymmetric-signatures, NSA-post |
| SLH-DSA | Recommended | Specialist uses (slow, large) | RA#asymmetric-signatures |
| ssh-mldsa44-ed25519 (composite, SSH only) | Recommended | RA's one exception to its no-composites rule; needs OpenSSH 10.6 | RA#asymmetric-signatures, NSA-post |
| RSA ≥ 3072, ECDSA P-384 (or P-521) | Stopgap |  | CSA, NSA-post |
| RSA-2048 | Avoid | Below the 3072 floor; the sources allow it only as a legacy concession | CSA footnote, NSA-post |
| ECDSA P-256, Ed25519/EdDSA, pairing-based (BLS) | Avoid | Likely weakened | CSA, NSA-post |
| DSA (finite field) | Avoid |  | CSA |
| Composite/hybrid signatures outside SSH | Not Recommended |  | RA#asymmetric-signatures |
| HashML-DSA, ML-DSA "semi-expanded" keys | Not Recommended | Use external-μ and 32-byte seeds | RA#asymmetric-signatures |
| LMS/XMSS for firmware or software signing | Stopgap | PQ-safe; ML-DSA preferred | CSA appendix, RA#asymmetric-signatures |
| LMS/XMSS for anything else | Avoid | Stateful; misuse breaks it | RA#asymmetric-signatures |
| FN-DSA | Not Recommended | Not standardized or available yet | RA#asymmetric-signatures |
| OpenPGP signatures | Avoid |  | RA#asymmetric-signatures |

- Where both ends are your own servers, RA suggests HMAC or random session
  tokens instead of signatures (e.g. signed JWT sessions).
- Auth is only as strong as its weakest trusted anchor: an ML-DSA leaf under a
  P-256 root is a P-256 chain (NSA-post).

### Certificates and PKI

| Choice | Verdict | Note | Source |
|---|---|---|---|
| Private PKI with ML-DSA-44 X.509 certificates | Recommended |  | RA#website-or-client-server-application-security, NSA-post |
| Roots RSA-3072 / P-384 | Stopgap |  | CSA |
| Roots RSA-2048 | Avoid | Legacy concession only | CSA footnote |
| Public website (WebPKI) certificates | Rated by the weakest key in the chain, leaf included | Public CAs can't issue PQ certificates yet. RA: use a popular, updated ACME client; Merkle Tree Certificates roll out in 2027. NSA-post: get ready to rotate WebPKI certificates. Chrome, Apple, Mozilla and Microsoft plan to stop trusting P-256 CAs by 15 March 2027 | RA#website-or-client-server-application-security, NSA-post, Go |
| Code and firmware signing | ML-DSA Recommended; LMS/XMSS, RSA ≥ 3072, P-384 Stopgap | Re-sign software, firmware and updates | CSA, RA |

### Symmetric encryption

AES-128 and AES-256 are both fine against quantum attacks: "Grover does not
matter" (RA). RA: "256-bit keys if you need to pick", but don't force 256-bit
TLS suites.

| Choice | Verdict | Note | Source |
|---|---|---|---|
| Cloud KMS | Recommended | Top pick in the cloud | RA#encrypting-data |
| XAES-256-GCM, XChaCha20-Poly1305 with random nonces | Recommended |  | RA#encrypting-data |
| Cobblestone-128 (or another STREAM construction) for data over a few MB | Recommended |  | RA#encrypting-data |
| AES-GCM-SIV | Recommended | If available everywhere | RA#encrypting-data |
| AES-128/256-GCM, ChaCha20-Poly1305 with random 96-bit nonces, under ~1 billion messages per key | Not Recommended | RA prefers XAES-256-GCM or XChaCha20-Poly1305; random 96-bit nonces are only ok if you know for certain you stay under ~1 billion messages per key | RA#encrypting-data |
| The same, past ~1 billion messages per key | Avoid | Nonce collisions | RA#encrypting-data |
| AES-GCM / ChaCha20-Poly1305 inside a standard protocol (TLS, SSH) | Recommended | The protocol manages nonces | RA |
| One huge message through a single AEAD call | Avoid |  | RA#encrypting-data |
| Unauthenticated modes: CBC, CTR, ECB, raw stream ciphers | Avoid |  | RA#encrypting-data |
| Key sizes other than 128 or 256 bits; non-uniform keys (passwords, hex strings) | Avoid |  | RA#symmetric-key-length |
| DES, 3DES, Blowfish, other ciphers with keys other than 128 or 256 bits | Avoid | "Avoid: anything other than 128 or 256 bits"; DES is broken outright | RA#symmetric-key-length |
| RC4 and other raw stream ciphers | Avoid | "Absolutely do not use unauthenticated stream ciphers" | RA#encrypting-data |
| Homemade AEAD constructions | Avoid |  | RA#encrypting-data |

### MACs

| Choice | Verdict | Note | Source |
|---|---|---|---|
| HMAC-SHA-256, HMAC-SHA-512 | Recommended |  | RA#symmetric-signatures |
| KMAC, keyed BLAKE3 (if already using those hashes) | Recommended |  | RA#symmetric-signatures |
| Standalone Poly1305 or GMAC, hash(key‖msg), encrypted hashes | Avoid |  | RA#symmetric-signatures |
| HMAC-SHA-1, HMAC-MD5 | Avoid | SHA-1 and MD5 are on the avoid list | RA#hash-algorithm |

### Hashes

| Choice | Verdict | Note | Source |
|---|---|---|---|
| SHA-512/256 (best), SHA-256, SHA-512 | Recommended |  | RA#hash-algorithm |
| SequenceHash (SHA-2) or TupleHash (SHA-3) for several fields | Recommended |  | RA#hash-algorithm |
| SHA-3, SHAKE128 (32-byte output) for general hashing | Not Recommended | "unnecessary (because SHA-2 is fine) and slow, but not wrong"; fine where Keccak is already there for ML-KEM/ML-DSA | RA#hash-algorithm |
| BLAKE2 | Not Recommended | "a weird choice these days" | RA#hash-algorithm |
| BLAKE3 | Not Recommended | Unless there's a clear reason and a trusted implementation | RA#hash-algorithm |
| MD5, SHA-1 | Avoid | Collisions are practical | RA#hash-algorithm |
| Truncation below 256 bits; homemade multi-field hashing (concatenation) | Avoid |  | RA#hash-algorithm |

### Passwords

| Choice | Verdict | Note | Source |
|---|---|---|---|
| Passkeys | Recommended | Preferred over passwords; not PQ, which is mostly fine | RA#password-handling |
| Argon2id m=64 MiB, t=2, p=1 | Recommended | Top pick | RA#password-handling |
| scrypt N=2^16, r=8, p=1 | Recommended |  | RA#password-handling |
| bcrypt | Not Recommended | 72-byte password limit (truncates or errors, depending on the library) | RA#password-handling |
| PBKDF2 | Not Recommended | Legacy | RA#password-handling |
| Plain or salted fast hashes (SHA-*, MD5) | Avoid |  | RA#password-handling |

### Randomness and IDs

| Choice | Verdict | Note | Source |
|---|---|---|---|
| OS CSPRNG (getrandom, crypto/rand, getRandomValues, …); 32-byte IDs | Recommended |  | RA#random-ids |
| UUIDv4 / 128-bit IDs | Recommended | Below ~2^48 values | RA#random-ids |
| Non-cryptographic PRNGs (math/rand, Math.random, rand()) for secrets | Avoid |  | RA#random-ids |
| Userspace RNGs (OpenSSL's), haveged, CPU jitter | Avoid |  | RA#random-ids |

### Protocols and libraries

| Choice | Verdict | Note | Source |
|---|---|---|---|
| TLS 1.3 with X25519MLKEM768 | Recommended |  | RA#website-or-client-server-application-security |
| Cloud ALB/NLB with a PQ policy; rustls, Go crypto/tls, BoringSSL, AWS-LC, s2n-tls | Recommended |  | RA#website-or-client-server-application-security |
| OpenSSL ≥ 3.5 | Not Recommended | Works; RA lists the libraries above instead | RA |
| OpenSSL < 3.5 | Avoid | No X25519MLKEM768 | RA |
| TLS 1.2 with CNSA 1.0 suites (ECDHE P-384, AES-256-GCM), only where TLS 1.3 is not possible | Stopgap | Can't use ML-KEM, so recorded traffic can be decrypted later | CSA |
| TLS 1.2 otherwise | Avoid | Can't use ML-KEM, so its key exchange is classical | RA, CSA |
| TLS 1.0/1.1, SSL | Avoid |  | RA |
| GnuTLS, Mbed TLS, wolfSSL, Botan, offbeat TLS libraries | Avoid | Histories of core failures | RA |
| OpenSSH ≥ 10.6 with ssh-mldsa44-ed25519 keys | Recommended | "update OpenSSH to 10.6 and rotate to ssh-mldsa44-ed25519 keys" | NSA-post |
| restic | Recommended | Fully symmetric | RA#online-backups |
| Tarsnap | Avoid | RSA capability keys | RA#online-backups |
| Custom transport protocol, homemade ACME client | Avoid |  | RA |
