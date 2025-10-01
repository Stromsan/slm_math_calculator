"""
calc_engine.py
---------------
Formelrechner (Länge/Fläche/Volumen) mit SI-Einheiten (m, m², m³).
Konstanten (π, e, …) kommen direkt aus SymPy, nicht als Eingaben.
"""

from typing import Dict, Any, List, Tuple
import sympy as sp

# ===== Konstanten (Symbolik) =====
CONSTANTS: Dict[str, sp.Expr] = {
    "pi": sp.pi,
    "e": sp.E,
    "i": sp.I,
    "infinity": sp.oo,
    "golden_ratio": sp.GoldenRatio,
}

# ===== Einheiten/Parsing =====
def to_meters(val_with_unit: str) -> float:
    if isinstance(val_with_unit, (int, float)):
        return float(val_with_unit)
    text = str(val_with_unit).strip().lower().replace(",", ".")
    if text.endswith("mm"): return float(text[:-2]) * 1e-3
    if text.endswith("cm"): return float(text[:-2]) * 1e-2
    if text.endswith("m"):  return float(text[:-1])
    return float(text)

def _split_assignments(text: str) -> List[str]:
    return [t.strip() for t in text.replace(";", ",").split(",") if t.strip()]

def _parse_params_from_text(text: str, expected: List[str]) -> Dict[str, float]:
    vals: Dict[str, float] = {}
    for tok in _split_assignments(text):
        if "=" not in tok: continue
        name, val = tok.split("=", 1)
        name = name.strip().lower()
        val = val.strip()
        if name in expected:
            try: vals[name] = to_meters(val)
            except: pass
    return vals

# ===== Rechenfunktionen (SI) =====
def calc_circle_area(r):            return float(sp.pi * r**2)
def calc_rect_area(a,b):            return float(a*b)
def calc_square_area(a):            return float(a**2)
def calc_triangle_area(g,h):        return float(sp.Rational(1,2)*g*h)
def calc_trapezoid_area(a,c,h):     return float(sp.Rational(1,2)*(a+c)*h)
def calc_parallelogram_area(a,h):   return float(a*h)
def calc_ellipse_area(a,b):         return float(sp.pi*a*b)

def calc_circ_circle(r):            return float(2*sp.pi*r)
def calc_perimeter_rectangle(a,b):  return float(2*(a+b))
def calc_perimeter_square(a):       return float(4*a)

def calc_pythagoras_hyp(a,b):       return float(sp.sqrt(a**2 + b**2))
def calc_pythagoras_leg(c,a):       return float(sp.sqrt(c**2 - a**2))

def calc_cube_volume(a):            return float(a**3)
def calc_cuboid_volume(a,b,c):      return float(a*b*c)
def calc_cylinder_volume(r,h):      return float(sp.pi*r**2*h)
def calc_sphere_volume(r):          return float(sp.Rational(4,3)*sp.pi*r**3)
def calc_cone_volume(r,h):          return float(sp.Rational(1,3)*sp.pi*r**2*h)

# ===== INTENT_SPECS =====
from typing import Dict, Any

INTENT_SPECS: Dict[str, Dict[str, Any]] = {
    # --- Fläche ---
    "flaeche_kreis":         {"dimension":"area","params":["r"],         "formula_latex":r"A = \pi r^2",            "compute":lambda v: calc_circle_area(v["r"]),                    "hints":"Radius angeben, z. B. r=3 cm."},
    "flaeche_rechteck":      {"dimension":"area","params":["a","b"],     "formula_latex":r"A = a \cdot b",           "compute":lambda v: calc_rect_area(v["a"], v["b"]),               "hints":"a,b angeben, z. B. a=2 m, b=30 cm."},
    "flaeche_quadrat":       {"dimension":"area","params":["a"],         "formula_latex":r"A = a^2",                 "compute":lambda v: calc_square_area(v["a"]),                    "hints":"Seitenlänge a."},
    "flaeche_dreieck":       {"dimension":"area","params":["g","h"],     "formula_latex":r"A = \frac{1}{2} g h",     "compute":lambda v: calc_triangle_area(v["g"], v["h"]),          "hints":"Grundlinie g und Höhe h."},
    "flaeche_trapez":        {"dimension":"area","params":["a","c","h"], "formula_latex":r"A = \frac{a+c}{2} h",     "compute":lambda v: calc_trapezoid_area(v["a"], v["c"], v["h"]),  "hints":"Parallele Seiten a,c und Höhe h."},
    "flaeche_parallelogramm":{"dimension":"area","params":["a","h"],     "formula_latex":r"A = a \cdot h",           "compute":lambda v: calc_parallelogram_area(v["a"], v["h"]),     "hints":"Grundseite a und Höhe h."},
    "flaeche_ellipse":       {"dimension":"area","params":["a","b"],     "formula_latex":r"A = \pi a b",             "compute":lambda v: calc_ellipse_area(v["a"], v["b"]),           "hints":"Halbachsen a,b."},

    # --- Umfang/Längen ---
    "umfang_kreis":          {"dimension":"length","params":["r"],       "formula_latex":r"U = 2\pi r",              "compute":lambda v: calc_circ_circle(v["r"]),                   "hints":"Radius r (oder über Durchmesser halbieren)."},
    "umfang_rechteck":       {"dimension":"length","params":["a","b"],   "formula_latex":r"U = 2(a+b)",              "compute":lambda v: calc_perimeter_rectangle(v["a"], v["b"]),    "hints":"Seiten a,b."},
    "umfang_quadrat":        {"dimension":"length","params":["a"],       "formula_latex":r"U = 4a",                  "compute":lambda v: calc_perimeter_square(v["a"]),              "hints":"Seitenlänge a."},

    # --- Pythagoras ---
    "pythagoras_hypotenuse": {"dimension":"length","params":["a","b"],   "formula_latex":r"c = \sqrt{a^2 + b^2}",    "compute":lambda v: calc_pythagoras_hyp(v["a"], v["b"]),         "hints":"Katheten a,b angeben → Hypotenuse c."},
    "pythagoras_seite":      {"dimension":"length","params":["c","a"],   "formula_latex":r"b = \sqrt{c^2 - a^2}",    "compute":lambda v: calc_pythagoras_leg(v["c"], v["a"]),         "hints":"Hypotenuse c und eine Kathete a → andere Kathete b."},

    # --- Volumen ---
    "volumen_wuerfel":       {"dimension":"volume","params":["a"],       "formula_latex":r"V = a^3",                 "compute":lambda v: calc_cube_volume(v["a"]),                   "hints":"Kantenlänge a."},
    "volumen_quader":        {"dimension":"volume","params":["a","b","c"],"formula_latex":r"V = a \cdot b \cdot c",  "compute":lambda v: calc_cuboid_volume(v["a"], v["b"], v["c"]),   "hints":"a,b,c angeben."},
    "volumen_zylinder":      {"dimension":"volume","params":["r","h"],   "formula_latex":r"V = \pi r^2 h",           "compute":lambda v: calc_cylinder_volume(v["r"], v["h"]),        "hints":"Radius r und Höhe h."},
    "volumen_kugel":         {"dimension":"volume","params":["r"],       "formula_latex":r"V = \tfrac{4}{3}\pi r^3", "compute":lambda v: calc_sphere_volume(v["r"]),                 "hints":"Radius r."},
    "volumen_kegel":         {"dimension":"volume","params":["r","h"],   "formula_latex":r"V = \tfrac{1}{3}\pi r^2 h","compute":lambda v: calc_cone_volume(v["r"], v["h"]),           "hints":"Radius r und Höhe h."},

    # --- Neue Einträge (Geometrie) ---
    "flaeche_dreieck_gh":    {"dimension":"area",    "params":["g","h"],     "formula_latex":r"A = \frac{1}{2} g h",    "compute":lambda v: calc_triangle_area(v["g"], v["h"]),     "hints":"Grundseite g, Höhe h."}, #Wiederholung, falls nur g,h bekannt
    "volumen_quader_abc":   {"dimension":"volume",  "params":["a","b","c"], "formula_latex":r"V = a \cdot b \cdot c",   "compute":lambda v: calc_cuboid_volume(v["a"], v["b"], v["c"]),  "hints":"Seiten a, b, c."}, #Wiederholung, falls nur a,b,c bekannt

    # --- Neue Einträge (Satz des Pythagoras) ---
    "pythagoras_c":         {"dimension":"length",  "params":["a","b"],     "formula_latex":r"c = \sqrt{a^2 + b^2}",   "compute":lambda v: calc_pythagoras_hyp(v["a"], v["b"]),         "hints":"Katheten a, b → Hypotenuse c."},
    "pythagoras_a":         {"dimension":"length",  "params":["c","b"],     "formula_latex":r"a = \sqrt{c^2 - b^2}",   "compute":lambda v: calc_pythagoras_leg(v["c"], v["b"]),         "hints":"Hypotenuse c, Kathete b → Kathete a."},
    "pythagoras_b":         {"dimension":"length",  "params":["c","a"],     "formula_latex":r"b = \sqrt{c^2 - a^2}",   "compute":lambda v: calc_pythagoras_leg(v["c"], v["a"]),         "hints":"Hypotenuse c, Kathete a → Kathete b."},

    # --- Neue Einträge (Algebra) ---
    "binom_1":              {"dimension":None,      "params":["a","b"],     "formula_latex":r"(a + b)^2 = a^2 + 2ab + b^2", "compute":lambda v: None, "hints":"Binomische Formel 1."},
    "binom_2":              {"dimension":None,      "params":["a","b"],     "formula_latex":r"(a - b)^2 = a^2 - 2ab + b^2", "compute":lambda v: None, "hints":"Binomische Formel 2."},
    "binom_3":              {"dimension":None,      "params":["a","b"],     "formula_latex":r"(a + b)(a - b) = a^2 - b^2", "compute":lambda v: None, "hints":"Binomische Formel 3."},
    #Quadratische Gleichung ist komplizierter, da es 2 Lösungen gibt.  Ich lasse sie hier aus, da es keine klare Dimension gibt.
    #"quadrat_gleichung":  {"dimension":None,      "params":["a","b","c"],   "formula_latex":r"x = \frac{-b \pm \sqrt{b^2 - 4ac}}{2a}", "compute":lambda v: None, "hints":"Koeffizienten a, b, c."},
    #Logarithmengesetze sind eher Regeln als Berechnungen, daher ausgelassen.

    # -- Trigonometrie ---
    "sin_def":              {"dimension":None,      "params":["gegenkathete", "hypotenuse"], "formula_latex":r"\sin(\alpha) = \frac{\text{Gegenkathete}}{\text{Hypotenuse}}", "compute":lambda v: None, "hints":"Gegenkathete und Hypotenuse."},
    "cos_def":              {"dimension":None,      "params":["ankathete", "hypotenuse"], "formula_latex":r"\cos(\alpha) = \frac{\text{Ankathete}}{\text{Hypotenuse}}", "compute":lambda v: None, "hints":"Ankathete und Hypotenuse."},
    "tan_def":              {"dimension":None,      "params":["gegenkathete", "ankathete"], "formula_latex":r"\tan(\alpha) = \frac{\text{Gegenkathete}}{\text{Ankathete}}", "compute":lambda v: None, "hints":"Gegenkathete und Ankathete."},
    "trig_ident":           {"dimension":None,      "params":[],           "formula_latex":r"\sin^2(\alpha) + \cos^2(\alpha) = 1", "compute":lambda v: None, "hints":"Trigonometrische Identität."}, #keine Parameter

    # --- Analysis ---
    "ableitung_potenz":     {"dimension":None,      "params":["n","x"],       "formula_latex":r"\frac{d}{dx} x^n = nx^{n-1}", "compute":lambda v: None, "hints":"Potenz n und Variable x."}, #eigentlich eher eine Regel
    "ableitung_sin":        {"dimension":None,      "params":["x"],         "formula_latex":r"\frac{d}{dx} \sin(x) = \cos(x)", "compute":lambda v: None, "hints":"Variable x."}, #eigentlich eher eine Regel
    "ableitung_cos":        {"dimension":None,      "params":["x"],         "formula_latex":r"\frac{d}{dx} \cos(x) = -\sin(x)", "compute":lambda v: None, "hints":"Variable x."}, #eigentlich eher eine Regel
    "integral_potenz":      {"dimension":None,      "params":["n","x"],       "formula_latex":r"\int x^n dx = \frac{x^{n+1}}{n+1} + C", "compute":lambda v: None, "hints":"Potenz n und Variable x."}, #eigentlich eher eine Regel
    "integral_sin":       {"dimension":None,      "params":["x"],         "formula_latex":r"\int \sin(x) dx = -\cos(x) + C", "compute":lambda v: None, "hints":"Variable x."}, #eigentlich eher eine Regel
    "integral_cos":        {"dimension":None,      "params":["x"],         "formula_latex":r"\int \cos(x) dx = \sin(x) + C", "compute":lambda v: None, "hints":"Variable x."}, #eigentlich eher eine Regel

    # --- Wahrscheinlichkeit ---
    "p_ereignis":           {"dimension":"probability", "params":["guenstige", "moegliche"], "formula_latex":r"P(A) = \frac{\text{Anzahl der günstigen Ergebnisse}}{\text{Anzahl aller möglichen Ergebnisse}}", "compute":lambda v: None, "hints":"Anzahl günstige und mögliche Ergebnisse."},

    # --- Mengenlehre ---
    "vereinigung":          {"dimension":None,      "params":[],           "formula_latex":r"A \cup B",             "compute":lambda v: None, "hints":"Vereinigung von Mengen (keine Berechnung)."},
    "schnittmenge":         {"dimension":None,      "params":[],           "formula_latex":r"A \cap B",             "compute":lambda v: None, "hints":"Schnittmenge von Mengen (keine Berechnung)."},
}

def can_compute(intent_name: str) -> bool:
    return intent_name in INTENT_SPECS

def compute_from_text(intent_name: str, text: str) -> Dict[str, Any]:
    spec = INTENT_SPECS.get(intent_name)
    if not spec:
        return {"ok": False, "reason": "Intent nicht bekannt."}

    params = spec["params"]
    values_si = _parse_params_from_text(text, params)
    missing = [p for p in params if p not in values_si]
    if missing:
        return {"ok": False, "reason": f"Fehlende Werte für: {', '.join(missing)}", "hint": spec.get("hints","")}

    try:
        numeric_si = float(spec["compute"](values_si))
    except Exception as e:
        return {"ok": False, "reason": f"Fehler bei Berechnung: {e}"}

    # symbolischer Ausdruck für Anzeige
    syms = {p: sp.Symbol(p) for p in params}
    expr = None
    try:
        name = intent_name
        if name == "flaeche_kreis":            expr = sp.pi*syms["r"]**2
        elif name == "flaeche_rechteck":       expr = syms["a"]*syms["b"]
        elif name == "flaeche_quadrat":        expr = syms["a"]**2
        elif name == "flaeche_dreieck":        expr = sp.Rational(1,2)*syms["g"]*syms["h"]
        elif name == "flaeche_trapez":         expr = sp.Rational(1,2)*(syms["a"]+syms["c"])*syms["h"]
        elif name == "flaeche_parallelogramm": expr = syms["a"]*syms["h"]
        elif name == "flaeche_ellipse":        expr = sp.pi*syms["a"]*syms["b"]
        elif name == "umfang_kreis":           expr = 2*sp.pi*syms["r"]
        elif name == "umfang_rechteck":        expr = 2*(syms["a"]+syms["b"])
        elif name == "umfang_quadrat":         expr = 4*syms["a"]
        elif name == "pythagoras_hypotenuse":  expr = sp.sqrt(syms["a"]**2 + syms["b"]**2)
        elif name == "pythagoras_seite":       expr = sp.sqrt(syms["c"]**2 - syms["a"]**2)
        elif name == "volumen_wuerfel":        expr = syms["a"]**3
        elif name == "volumen_quader":         expr = syms["a"]*syms["b"]*syms["c"]
        elif name == "volumen_zylinder":       expr = sp.pi*syms["r"]**2*syms["h"]
        elif name == "volumen_kugel":          expr = sp.Rational(4,3)*sp.pi*syms["r"]**3
        elif name == "volumen_kegel":          expr = sp.Rational(1,3)*sp.pi*syms["r"]**2*syms["h"]
        elif name == "pythagoras_c": expr = sp.sqrt(syms["a"]**2 + syms["b"]**2)
        elif name == "pythagoras_a": expr = sp.sqrt(syms["c"]**2 - syms["b"]**2)
        elif name == "pythagoras_b": expr = sp.sqrt(syms["c"]**2 - syms["a"]**2)
    except Exception:
        expr = None

    return {
        "ok": True,
        "numeric_value": numeric_si,
        "formula_latex": spec["formula_latex"],
        "symbolic_latex": sp.latex(expr) if expr is not None else None,
        "used_values": values_si,
        "dimension": spec.get("dimension")
    }

def constants_info() -> List[Tuple[str,str]]:
    return [("pi", r"\pi"), ("e", r"e"), ("i", r"\mathrm{i}"), ("infinity", r"\infty"), ("golden\\_ratio", r"\varphi")]