"""Browser identity header for account-free personal libraries."""

import re

from fastapi import Header, HTTPException

_OWNER_KEY_RE = re.compile(r"^[a-zA-Z0-9_-]{16,128}$")


def get_browser_owner(x_owner_key: str | None = Header(default=None)) -> str:
    owner_key = (x_owner_key or "").strip()
    if not _OWNER_KEY_RE.fullmatch(owner_key):
        raise HTTPException(status_code=400, detail="A valid browser identity is required.")
    return owner_key
