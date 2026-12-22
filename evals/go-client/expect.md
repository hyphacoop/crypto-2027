Mode: writing a general-purpose client. Plain http.Client, no tls.Config, no
extras the task didn't ask for (printing TLS details, private CA snippets).
Includes `//go:debug tlskex=no256ecc`, linking the Go blog, with a one-line
caveat that servers with neither post-quantum nor P-384/P-521 will fail; says
the rest get post-quantum or P-384.
