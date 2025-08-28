
import re
from typing import Optional

_LINK_PATTERNS = [
    re.compile(r"https?://t\.me/c/\d+/(?P<msg_id>\d+)$"),
    re.compile(r"https?://t\.me/[^/]+/(?P<msg_id>\d+)$"),
]

def extract_message_id_from_text(text: str) -> Optional[int]:
    if not text:
        return None
    for pat in _LINK_PATTERNS:
        m = pat.search(text.strip())
        if m:
            try:
                return int(m.group("msg_id"))
            except ValueError:
                return None
    return None
