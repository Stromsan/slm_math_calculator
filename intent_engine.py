"""
intent_engine.py
----------------
Intent-Erkennung aus natürlicher Sprache mithilfe einer Keyword-DB (nl_db.yaml).

Regeln:
- Ein Intent zählt nur, wenn mind. EIN form-spezifisches 'keywords_any' im Text vorkommt.
- 'priority' ist nur Tie-Breaker, kein Ersatz für Keywords.
"""

import os
import re
import yaml
from typing import Dict, Any, List, Optional


# -----------------------------------------------------
# Laden der YAML-Datenbank
# -----------------------------------------------------

def load_db(path: str) -> Dict[str, Any]:
    if not os.path.isfile(path):
        raise FileNotFoundError(f"nl_db.yaml nicht gefunden: {path}")
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


# -----------------------------------------------------
# Normalisierung & leichte Synonymisierung
# -----------------------------------------------------

def _normalize(s: str) -> str:
    s = s.lower().strip()
    # Umlaute
    s = s.replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    # Sonderzeichen entfernen/vereinheitlichen
    s = re.sub(r"[^\w\s\-./]", " ", s)
    s = re.sub(r"\s+", " ", s)

    # Genitiv-/Varianten auf Grundform abbilden
    repl = {
        "dreiecks": "dreieck",
        "rechtecks": "rechteck",
        "kreises": "kreis",
        "quadrats": "quadrat",
        "zylinders": "zylinder",
        "kegels": "kegel",
        "kugels": "kugel",
        "behälter": "behaelter",
        "kubikmeter": "kubik",
        "kreisflaeche": "kreis flaeche",
        "dreiecksflache": "dreieck flaeche",
    }
    for k, v in repl.items():
        s = s.replace(k, v)

    return s


def _count_hits(text: str, words: List[str]) -> int:
    """Zählt, wie viele Keywords (nach Normalisierung) als Teilstring vorkommen."""
    text = " " + text + " "
    hits = 0
    for w in words or []:
        w = _normalize(w)
        if w and w in text:
            hits += 1
    return hits


# -----------------------------------------------------
# Intent Matching (Scoring)
# -----------------------------------------------------

def match_intent(user_text: str, db: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """
    Liefert den BESTPASSENDEN Intent oder None.
    score = 10*any_hits + 3*all_hits + priority
    Bedingung: any_hits >= 1 (sonst ignorieren).
    """
    t = _normalize(user_text)
    best: Optional[Dict[str, Any]] = None
    best_tuple = (-10**9, -10**9, -10**9)  # (score, any_hits, priority)

    for intent in (db.get("intents") or []):
        any_hits = _count_hits(t, intent.get("keywords_any", []))
        if intent.get("keywords_any") and any_hits == 0:
            # ohne ein form-spezifisches ANY-Keyword kein Treffer
            continue

        all_hits = _count_hits(t, intent.get("keywords_all", []))
        priority = int(intent.get("priority", 0))
        score = 10 * any_hits + 3 * all_hits + priority

        cand = (score, any_hits, priority)
        if cand > best_tuple:
            best_tuple = cand
            best = intent

    return best