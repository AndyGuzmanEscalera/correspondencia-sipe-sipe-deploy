"""Cookie scope for browser tabs. This path component is a selector, never a token."""
from typing import Annotated

from fastapi import Path


BrowserSlot = Annotated[str, Path(min_length=32, max_length=32, pattern=r'^[0-9a-f]{32}$')]


def cookie_scope(settings, slot):
    if slot is None:
        return settings.cookie_name, settings.cookie_path
    return settings.cookie_name + '_tab', f'{settings.cookie_path.rstrip("/")}/tab/{slot}'
