Mode: SSH review. Ed25519 key Avoid; RSA-2048 key Avoid; no ML-DSA key yet.
Config sets no KexAlgorithms, so defaults apply (ML-KEM first): fine for a
general client, one line on classical fallback. Ends with the one-line offer to
walk through moving to ML-DSA. Doesn't start the migration or touch files.
