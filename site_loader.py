"""Load site_config.json merged with safe defaults (no crash if file missing)."""
from __future__ import annotations

import copy
import json
import logging
from pathlib import Path
from typing import Any, Dict

log = logging.getLogger("rgitweb")

DEFAULT_SITE: Dict[str, Any] = {
    "announcement": "",
    "disclaimer": (
        "Automated answers may be incomplete. Confirm important details on the official GCOEK website."
    ),
    "quick_links": [
        {"label": "Official GCOEK Portal", "url": "https://www.gcoekolhapur.ac.in/"},
        {"label": "Admissions", "url": "https://www.gcoekolhapur.ac.in/"},
    ],
    "faq": [],
}


def _deep_merge(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    out = copy.deepcopy(base)
    for k, v in override.items():
        if k in out and isinstance(out[k], dict) and isinstance(v, dict):
            out[k] = _deep_merge(out[k], v)  # type: ignore[assignment]
        else:
            out[k] = v
    return out


def load_site_config(base_dir: Path) -> Dict[str, Any]:
    path = base_dir / "site_config.json"
    cfg = copy.deepcopy(DEFAULT_SITE)
    if not path.is_file():
        return cfg
    try:
        with open(path, encoding="utf-8") as f:
            user = json.load(f)
        if isinstance(user, dict):
            cfg = _deep_merge(cfg, user)
    except (json.JSONDecodeError, OSError) as e:
        log.warning("site_config.json: %s", e)
    return cfg
