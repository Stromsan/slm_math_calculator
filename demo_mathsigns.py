import os
import re
import json
import argparse
from typing import List, Dict, Any, Optional

from op_suggester import suggest_by_rules


def try_load_llm(model_path: str):
    """Lädt das GGUF-Modell über llama-cpp-python oder gibt None zurück."""
    try:
        from llama_cpp import Llama
    except Exception:
        return None

    try:
        llm = Llama(
            model_path=model_path,
            n_ctx=8192,                    # größerer Kontext; Warnung ist unkritisch
            n_threads=os.cpu_count() or 4,
            verbose=False
        )
        return llm
    except Exception:
        return None


def find_model_path() -> Optional[str]:
    """Sucht MODEL_PATH (env) oder models/qwen2.5-1.5b-instruct-q4_k_m.gguf im Projekt."""
    env = os.environ.get("MODEL_PATH")
    if env and os.path.isfile(env):
        return env
    here = os.path.dirname(__file__)
    cand = os.path.join(here, "models", "qwen2.5-1.5b-instruct-q4_k_m.gguf")
    if os.path.isfile(cand):
        return cand
    return None


def _extract_json_list(text: str) -> Optional[str]:
    """
    Sucht die erste JSON-Liste im Text: [...] (auch wenn davor/dahinter Müll steht).
    Korrigiert einfache Fälle mit fehlenden Anführungszeichen/Kommas NICHT – wir parsen streng.
    """
    # Entferne Codefences
    t = text.strip()
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", t, flags=re.IGNORECASE)

    # Finde die erste '[' und versuche, die passende schließende ']' zu finden (Klammerzählen)
    start = t.find("[")
    if start == -1:
        return None
    depth = 0
    for i in range(start, len(t)):
        if t[i] == "[":
            depth += 1
        elif t[i] == "]":
            depth -= 1
            if depth == 0:
                candidate = t[start:i+1]
                return candidate
    return None


def ask_llm(llm, text: str, debug: bool = False) -> List[Dict[str, Any]]:
    """Fragt das LLM mit Qwen-ChatML an. Gibt Liste von {symbol, reason, ...} zurück oder []."""
    if llm is None:
        return []

    system = (
        "Du hilfst, zu einer kurzen deutschen Aufgabenbeschreibung passende mathematische Symbole vorzuschlagen. "
        "Gib eine JSON-Liste von Objekten mit Feldern 'symbol' und 'reason' zurück. "
        "Verwende NUR einfache Symbole wie: ×, /, +, -, =, ≠, ≤, ≥, ∫, d/dx, lim, ∪, ∩, ∝. "
        "Antworte ausschließlich mit gültigem JSON (Liste) – ohne zusätzlichen Text."
    )
    user = f"Aufgabe: {text}\nGib NUR JSON aus, ohne zusätzlichen Text."

    # Qwen-ChatML
    prompt = (
        "<|im_start|>system\n" + system + "\n<|im_end|>\n"
        "<|im_start|>user\n" + user + "\n<|im_end|>\n"
        "<|im_start|>assistant\n"
    )

    try:
        out = llm(
            prompt,
            max_tokens=256,
            temperature=0.0,
            stop=["<|im_end|>"]
        )
        raw = out["choices"][0]["text"]
        raw_stripped = raw.strip()

        if debug:
            print("----- LLM RAW START -----")
            print(raw_stripped)
            print("----- LLM RAW END -----")

        # 1) Strikter Versuch
        try:
            data = json.loads(raw_stripped)
        except Exception:
            # 2) Robust: JSON-Liste aus dem Rohtext extrahieren
            candidate = _extract_json_list(raw_stripped)
            if not candidate:
                return []
            data = json.loads(candidate)

        results = []
        for item in data:
            sym = str(item.get("symbol", "")).strip()
            reason = str(item.get("reason", "")).strip()
            if sym:
                results.append({
                    "symbol": sym,
                    "reason": reason or "LLM-Vorschlag",
                    "source": "llm",
                    "confidence": 0.55
                })
        return results

    except Exception:
        return []


def merge_results(rule_items: List[Dict[str, Any]], llm_items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Führt Regel- und LLM-Ergebnisse zusammen, dedupliziert nach 'symbol'."""
    merged: Dict[str, Dict[str, Any]] = {}
    for it in rule_items + llm_items:
        s = it["symbol"]
        if s not in merged:
            merged[s] = it
        else:
            merged[s]["confidence"] = max(merged[s].get("confidence", 0.0), it.get("confidence", 0.0))
            if merged[s].get("source") != it.get("source"):
                merged[s]["source"] = "rule+llm"
    return sorted(merged.values(), key=lambda x: (-x.get("confidence", 0.0), x["symbol"]))


def main():
    ap = argparse.ArgumentParser(description="Mathe-Operatoren-Suggester (Regeln + optional LLM)")
    ap.add_argument("-t", "--text", type=str, help="Aufgabenbeschreibung in natürlicher Sprache")
    ap.add_argument("--json", action="store_true", help="JSON-Ausgabe")
    ap.add_argument("--debug-llm", action="store_true", help="Rohantwort des Modells anzeigen (Fehlersuche)")
    args = ap.parse_args()

    if not args.text:
        try:
            args.text = input("Kurz beschreiben (z.B. 'fläche eines rechtecks berechnen'): ").strip()
        except KeyboardInterrupt:
            return

    # 1) Regeln
    rule_items = suggest_by_rules(args.text)

    # 2) LLM (wenn Modell vorhanden)
    model_path = find_model_path()
    llm = try_load_llm(model_path) if model_path else None
    llm_items = ask_llm(llm, args.text, debug=args.debug_llm) if llm else []

    # 3) Zusammenführen
    results = merge_results(rule_items, llm_items)

    # 4) Ausgabe
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        if not results:
            print("• (keine Vorschläge) – bitte genauer beschreiben")
        else:
            for it in results:
                print(f"• {it['symbol']}  ({it['reason']})")


if __name__ == "__main__":
    main()
