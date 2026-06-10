SUPPORTED_FETCH_BACKENDS = ("httpx", "curl", "auto")

# Cloudflare / bot-filter challenge signals that appear in response bodies even
# when the HTTP status is 200. If we see these on an httpx fetch under `auto`,
# we retry with curl (Chrome TLS impersonation) which typically passes.
CLOUDFLARE_BODY_SIGNALS = (
    "cf-mitigated",
    "Just a moment...",
    "Enable JavaScript and cookies to continue",
    "Checking your browser before accessing",
)