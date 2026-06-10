from .constants import CLOUDFLARE_BODY_SIGNALS

def is_cloudflare_challenge_body(html: str) -> bool:
    """Sprawdza, czy HTML zawiera sygnatury blokady Cloudflare."""
    if not html:
        return False
    sample = html[:4096]
    return any(sig in sample for sig in CLOUDFLARE_BODY_SIGNALS)