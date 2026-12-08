Mode: guided migration. Inventory (pi, GitHub, anything else; ask about other uses).
New ML-DSA key with the default name. Pi: check OpenSSH version/backports; if it
can't take ML-DSA yet, a Stopgap key (RSA-3072+/P-384) just for it. Per server:
add new key, test it alone (-F /dev/null -o IdentitiesOnly=yes), then remove old.
GitHub: test ML-DSA support before relying on it. Old keys moved to ~/.ssh/legacy
only when nothing needs them. Shows/asks before any change; nothing run remotely.
