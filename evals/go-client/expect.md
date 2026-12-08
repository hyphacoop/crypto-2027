Mode: writing a general-purpose client. Plain http.Client, no tls.Config at all,
nothing extra. One chat line: servers without post-quantum support get classical
key exchange; pinning X25519MLKEM768 is the option if it only talks to your own
servers.
