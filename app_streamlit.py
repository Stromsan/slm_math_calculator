import os
import streamlit as st

from intent_engine import load_db, match_intent
from op_suggester import suggest_by_rules
from demo_mathsigns import find_model_path, try_load_llm, ask_llm, merge_results
from calc_engine import can_compute, compute_from_text, INTENT_SPECS

# ------------------ Feste Templates für Symbolfälle (ohne Rechenkern) ------------------
import math

FORMULAS = {
    "×": ("A = a × b", r"A = a \times b", "*"),  # Fläche Rechteck
    "d/dx": ("d/dx f(x)", r"\frac{d}{dx} f(x)", None), # Ableitung (generell)
    "∫": ("∫ f(x) dx", r"\int f(x)\,dx", None), # Integral (generell)
    "lim": ("lim_{x→a} f(x)", r"\lim_{x\to a} f(x)", None), # Grenzwert
    "=": ("a = b", r"a = b", "=="), # Gleichheit
    "≠": ("a ≠ b", r"a \ne b", "!="), # Ungleichheit
    "≤": ("x ≤ y", r"x \le y", "<="), # Kleiner gleich
    "≥": ("x ≥ y", r"x \ge y", ">="), # Größer gleich
    "∪": ("A ∪ B", r"A \cup B", None), # Vereinigung
    "∩": ("A ∩ B", r"A \cap B", None), # Schnittmenge
    "∝": ("y ∝ x  (→ y = k·x)", r"y = k \cdot x", None), # Proportionalität
    "V": ("V = (vom Körper abhängig)", r"V = \text{(abhängig von der Form)}", None), # Volumen (Körperabhängig)
    "+": ("a + b", r"a + b", "+"), # Addition
    "-": ("a - b", r"a - b", "-"), # Subtraktion
    "/": ("a / b", r"a / b", "/"), # Division
    "^": ("a ^ b", r"a ^ b", "**"), # Potenzierung
    "√": ("√x", r"\sqrt{x}", "sqrt"), # Quadratwurzel
    "|x|": ("|x|", r"\left|x\right|", "abs"), # Betrag
    "sin": ("sin(x)", r"\sin(x)", "sin"), # Sinus
    "cos": ("cos(x)", r"\cos(x)", "cos"), # Cosinus
    "tan": ("tan(x)", r"\tan(x)", "tan"), # Tangens
    "pi": ("π", r"\pi", "pi"), # Pi
    "e": ("e", r"e", "e"), # Eulersche Zahl

    # Geometrie
    "A_Rechteck": ("A = a × b", r"A = a \times b", "*"),  # Fläche Rechteck (wiederholt, aber zur Vollständigkeit)
    "U_Rechteck": ("U = 2a + 2b", r"U = 2a + 2b", None), # Umfang Rechteck (keine direkte Berechnung, da Stringmanipulation)
    "A_Quadrat": ("A = a^2", r"A = a^2", "**"), # Fläche Quadrat
    "U_Quadrat": ("U = 4a", r"U = 4a", None), # Umfang Quadrat (keine direkte Berechnung)
    "A_Dreieck": ("A = 1/2 * g * h", r"A = \\frac{1}{2} g h", None), # Fläche Dreieck
    "U_Dreieck": ("U = a + b + c", r"U = a + b + c", "+"), # Umfang Dreieck (braucht Summe)

    #Satz des Pythagoras - jetzt 3 separate Formeln:
    "Pythagoras_c": ("c = √(a^2 + b^2)", r"c = \\sqrt{a^2 + b^2}", "hypotenuse"), # c berechnen
    "Pythagoras_a": ("a = √(c^2 - b^2)", r"a = \\sqrt{c^2 - b^2}", "kathete_a"), # a berechnen
    "Pythagoras_b": ("b = √(c^2 - a^2)", r"b = \\sqrt{c^2 - a^2}", "kathete_b"), # b berechnen

    "A_Kreis": ("A = πr^2", r"A = \\pi r^2", None), # Fläche Kreis
    "U_Kreis": ("U = 2πr", r"U = 2 \\pi r", None), # Umfang Kreis
    "V_Wuerfel": ("V = a^3", r"V = a^3", "**"), # Volumen Würfel
    "V_Quader": ("V = a × b × h", r"V = a \\times b \\times h", None), # Volumen Quader
    "V_Zylinder": ("V = πr^2h", r"V = \\pi r^2 h", None), # Volumen Zylinder
    "V_Kegel": ("V = 1/3 * πr^2h", r"V = \\frac{1}{3} \\pi r^2 h", None), # Volumen Kegel
    "V_Kugel": ("V = 4/3 * πr^3", r"V = \\frac{4}{3} \\pi r^3", None), # Volumen Kugel

    # Algebra
    "Binom_1": ("(a + b)^2 = a^2 + 2ab + b^2", r"(a + b)^2 = a^2 + 2ab + b^2", None), # Binomische Formel 1
    "Binom_2": ("(a - b)^2 = a^2 - 2ab + b^2", r"(a - b)^2 = a^2 + 2ab + b^2", None), # Binomische Formel 2
    "Binom_3": ("(a + b)(a - b) = a^2 - b^2", r"(a + b)(a - b) = a^2 - b^2", None), # Binomische Formel 3
    "Quadrat_Gleichung": ("x = (-b ± √(b^2 - 4ac)) / 2a", r"x = \\frac{-b \\pm \\sqrt{b^2 - 4ac}}{2a}", None), # Quadratische Gleichung (Mitternachtsformel)
    "Log_Gesetze": ("log_b(x*y) = log_b(x) + log_b(y), log_b(x/y) = log_b(x) - log_b(y), log_b(x^n) = n*log_b(x)", r"\log_b(x*y) = \\log_b(x) + \\log_b(y), \\log_b(x/y) = \\log_b(x) - \\log_b(y), \\log_b(x^n) = n*\\log_b(x)", None), # Logarithmengesetze

    # Trigonometrie
    "sin_def": ("sin(α) = Gegenkathete / Hypotenuse", r"\\sin(\\alpha) = \\frac{\\text{Gegenkathete}}{\\text{Hypotenuse}}", None), # Sinus Definition
    "cos_def": ("cos(α) = Ankathete / Hypotenuse", r"\\cos(\\alpha) = \\frac{\\text{Ankathete}}{\\text{Hypotenuse}}", None), # Cosinus Definition
    "tan_def": ("tan(α) = Gegenkathete / Ankathete", r"\\tan(\\alpha) = \\frac{\\text{Gegenkathete}}{\\text{Ankathete}}", None), # Tangens Definition
    "Trig_Ident": ("sin^2(α) + cos^2(α) = 1", r"\\sin^2(\\alpha) + \\cos^2(\\alpha) = 1", None), # Trigonometrische Identität

    # Analysis
    "Ableitung_Potenz": ("d/dx x^n = nx^(n-1)", r"\frac{d}{dx} x^n = nx^{n-1}", None), # Ableitung Potenz
    "Ableitung_Sin": ("d/dx sin(x) = cos(x)", r"\frac{d}{dx} \\sin(x) = \\cos(x)", "cos"), # Ableitung Sinus
    "Ableitung_Cos": ("d/dx cos(x) = -sin(x)", r"\frac{d}{dx} \\cos(x) = -\\sin(x)", None), # Ableitung Cosinus
    "Integral_Potenz": ("∫ x^n dx = (x^(n+1)) / (n+1) + C", r"\int x^n dx = \\frac{x^{n+1}}{n+1} + C", None), # Integral Potenz
    "Integral_Sin": ("∫ sin(x) dx = -cos(x) + C", r"\int \\sin(x) dx = -\\cos(x) + C", None), # Integral Sinus
    "Integral_Cos": ("∫ cos(x) dx = sin(x) + C", r"\int \\cos(x) dx = \\sin(x)", "sin"), # Integral Cosinus

    # Wahrscheinlichkeit
    "P_Ereignis": ("P(A) = Anzahl der günstigen Ergebnisse / Anzahl aller möglichen Ergebnisse", r"P(A) = \\frac{\\text{Anzahl der günstigen Ergebnisse}}{\\text{Anzahl aller möglichen Ergebnisse}}", None), # Wahrscheinlichkeit

    #Mengenlehre (keine direkten Operatoren in Python, daher alle None)
    "Vereinigung": ("A ∪ B", r"A \cup B", None),
    "Schnittmenge": ("A ∩ B", r"A \cap B", None),
}


# --------- Einheiten (Längen) -> Meter, für Anzeige-Umrechnung -------------
LENGTH_FACTORS = {"mm": 1e-3, "cm": 1e-2, "m": 1.0}
LENGTH_UNITS = ["(einheitlos/SI)", "mm", "cm", "m"]

@st.cache_resource
def _load_db_cached(db_path: str):
    return load_db(db_path)

def _nice_symbol(name: str) -> str:
    mapping = {
        "laenge": "a", "länge": "a",
        "breite": "b",
        "hoehe": "h", "höhe": "h",
        "radius": "r",
        "durchmesser": "d",
        "seitenlaenge": "a", "seitenlänge": "a",
        "grundlinie": "g", "grundseite": "g",
    }
    return mapping.get(name, name)

def reset_state():
    for k in list(st.session_state.keys()):
        if k.startswith("py_cached_") or k.startswith("streamlit"):
            continue
        del st.session_state[k]

def ensure_state_defaults():
    st.session_state.setdefault("query", "")
    st.session_state.setdefault("use_llm", True)
    st.session_state.setdefault("show_debug", False)
    st.session_state.setdefault("active_panel", False)
    st.session_state.setdefault("panel_intent_name", None)
    st.session_state.setdefault("panel_disp", None)
    st.session_state.setdefault("panel_latex", None)
    st.session_state.setdefault("panel_user_text", "")
    st.session_state.setdefault("panel_params", [])
    st.session_state.setdefault("last_results", None)
    st.session_state.setdefault("last_best_symbol", None)

def _infer_display_length_unit(params):
    """'mm'/'cm'/'m', wenn alle Parameter dieselbe Längeneinheit haben; sonst None."""
    units = []
    for p in params:
        u = st.session_state.get(f"unit_{p}", "(einheitlos/SI)")
        if u in LENGTH_FACTORS:
            units.append(u)
    units = list(set(units))
    if len(units) == 1:
        return units[0]
    return None

# === NEU: length/area/volume korrekt beschriften ===
def _unit_label(unit: str, dim: str) -> str:
    if dim == "length":
        return unit if unit in LENGTH_FACTORS else "m"
    if dim == "area":
        return f"{unit}²" if unit in LENGTH_FACTORS else "m²"
    if dim == "volume":
        return f"{unit}³" if unit in LENGTH_FACTORS else "m³"
    return ""

def _convert_value(value_si: float, display_unit: str, dim: str) -> float:
    """Wandelt SI (m, m², m³) in die gewünschte Anzeigeeinheit um."""
    if display_unit not in LENGTH_FACTORS:
        return value_si
    f = LENGTH_FACTORS[display_unit]
    power = 1 if dim == "length" else (2 if dim == "area" else 3)
    return value_si / (f ** power)

def main():
    st.set_page_config(page_title="Formel-Finder", page_icon="🧮", layout="centered")
    ensure_state_defaults()

    # Kopfzeile + Refresh
    col_l, col_r = st.columns([1, 0.22])
    with col_l:
        st.title("🧮 Formel-Finder")
    with col_r:
        if st.button("Refresh", type="secondary"):
            reset_state()
            st.rerun()

    st.write(
        "Gib eine kurze Beschreibung ein, z. B. **„Fläche eines Kreises“**, "
        "**„Inhalt eines Zylinders radius höhe“**, **„Fläche eines Dreiecks“**, "
        "**„Pythagoras Hypotenuse“**, **„Umfang eines Kreises“**."
    )

    st.session_state.query = st.text_input(
        "Beschreibung",
        value=st.session_state.query,
        placeholder="z. B. Fläche Dreieck, Volumen Quader, Umfang Kreis …",
    )

    c1, c2 = st.columns(2)
    with c1:
        st.session_state.use_llm = st.toggle("LLM nutzen (falls Modell vorhanden)", value=st.session_state.use_llm)
    with c2:
        st.session_state.show_debug = st.toggle("Details anzeigen", value=st.session_state.show_debug)

    if st.button("Formel suchen"):
        t = st.session_state.query.strip()
        st.session_state.panel_user_text = t
        st.session_state.active_panel = False
        st.session_state.panel_intent_name = None
        st.session_state.panel_disp = None
        st.session_state.panel_latex = None
        st.session_state.panel_params = []
        st.session_state.last_results = None
        st.session_state.last_best_symbol = None

        if t:
            db_path = os.path.join(os.path.dirname(__file__), "nl_db.yaml")
            db = _load_db_cached(db_path)
            hit = match_intent(t, db)

            if hit:
                st.session_state.panel_intent_name = hit.get("name", None)
                st.session_state.panel_disp = hit.get("display", None)
                st.session_state.panel_latex = hit.get("latex", None)
                if can_compute(st.session_state.panel_intent_name) and st.session_state.panel_intent_name in INTENT_SPECS:
                    st.session_state.panel_params = INTENT_SPECS[st.session_state.panel_intent_name]["params"]
                else:
                    st.session_state.panel_params = []
                st.session_state.active_panel = True
            else:
                rule_items = suggest_by_rules(t)
                llm_items = []
                if st.session_state.use_llm:
                    model_path = find_model_path()
                    if model_path and os.path.isfile(model_path):
                        llm = try_load_llm(model_path)
                        if llm is not None:
                            llm_items = ask_llm(llm, t, debug=st.session_state.show_debug)
                results = merge_results(rule_items, llm_items)
                st.session_state.last_results = results
                if results:
                    st.session_state.last_best_symbol = results[0]["symbol"]
                st.session_state.active_panel = True

        st.rerun()

    # ================= Panel: Ergebnis + Parameter =================
    if st.session_state.active_panel:
        st.subheader("Ergebnis")

        if st.session_state.panel_intent_name:
            # Große Anzeige
            with st.container(border=True):
                if st.session_state.panel_disp:
                    st.markdown(
                        f"<div style='font-size:1.4rem;font-weight:700;margin-bottom:0.25rem'>{st.session_state.panel_disp}</div>",
                        unsafe_allow_html=True
                    )
                if st.session_state.panel_latex:
                    st.latex(st.session_state.panel_latex)

            # Rechenformular nur, wenn Rechenkern vorhanden
            if can_compute(st.session_state.panel_intent_name) and st.session_state.panel_intent_name in INTENT_SPECS:
                spec = INTENT_SPECS[st.session_state.panel_intent_name]
                params = spec["params"]
                dim = spec.get("dimension", "length")  # Korrigiert: Pythagoras hat Dimension "length"

                st.write("### Werte eintragen")
                if hint := spec.get("hints"):
                    st.caption(hint)

                # ------- Formular: bleibt erhalten, rechnet erst bei Submit -------
                with st.form(key=f"form_{st.session_state.panel_intent_name}", clear_on_submit=False):
                    # Mehrere Parameter → Spalten; ein Parameter → ohne 'with'-Spalte
                    if len(params) > 1:
                        cols = st.columns(len(params))
                    else:
                        cols = None

                    assignments = []
                    for i, p in enumerate(params):
                        label = _nice_symbol(p)

                        if cols is not None:
                            with cols[i]:
                                val = st.number_input(
                                    f"{label} =",
                                    value=st.session_state.get(f"val_{p}", None),
                                    step=0.1, format="%.6f", key=f"val_{p}"
                                )
                                unit = st.selectbox(
                                    "Einheit",
                                    options=LENGTH_UNITS,  # alle Längen werden in m umgerechnet
                                    index=st.session_state.get(f"unit_idx_{p}", 0),
                                    key=f"unit_{p}"
                                )
                        else:
                            val = st.number_input(
                                f"{label} =",
                                value=st.session_state.get(f"val_{p}", None),
                                step=0.1, format="%.6f", key=f"val_{p}"
                            )
                            unit = st.selectbox(
                                "Einheit",
                                options=LENGTH_UNITS,
                                index=st.session_state.get(f"unit_idx_{p}", 0),
                                key=f"unit_{p}"
                            )

                        st.session_state[f"unit_idx_{p}"] = LENGTH_UNITS.index(unit)
                        if val is not None:
                            if unit == "(einheitlos/SI)":
                                assignments.append(f"{p}={val}")
                            else:
                                assignments.append(f"{p}={val} {unit}")

                    #Check which Pythagoras site is requested, so the correct calculation can be performed, and the correct output is displayed.
                    pythagoras_choice = None
                    if st.session_state.panel_intent_name in ["pythagoras_hypotenuse", "pythagoras_seite"]:
                        if st.session_state.panel_intent_name == "pythagoras_hypotenuse":
                            pythagoras_choice = "c"
                        else:
                            pythagoras_choice = st.radio("Welche Kathete soll berechnet werden?", ["a", "b"], horizontal=True)
                        st.session_state["pythagoras_choice"] = pythagoras_choice

                    do_calc = st.form_submit_button("Berechnen", type="primary")

                if do_calc:
                    assignment_text = ", ".join(assignments)
                    combined = (
                        f"{st.session_state.panel_user_text}; {assignment_text}"
                        if assignment_text else st.session_state.panel_user_text
                    )
                    
                    #Now change the intent name depending on what site should be calculated so that we can use the different calculation routes defined in calc_engine.py.
                    intent=st.session_state.panel_intent_name
                    if intent == "pythagoras_hypotenuse":
                        intent = "pythagoras_c"
                    elif intent == "pythagoras_seite":
                        if st.session_state["pythagoras_choice"] == "a":
                            intent = "pythagoras_a"
                        else:
                            intent = "pythagoras_b"
                            
                    res = compute_from_text(intent, combined)

                    st.divider()
                    if not res["ok"]:
                        st.info(res["reason"])
                        if res.get("hint"):
                            st.caption(res["hint"])
                    else:
                        st.write("### Ergebnis")

                        # SI-Einheit bestimmen
                        if dim == "length":
                            si_unit = "m"
                        elif dim == "area":
                            si_unit = "m²"
                        else:
                            si_unit = "m³"

                        si_val = res["numeric_value"]

                        # Anzeigeeinheit aus Eingabefeldern ableiten (nur bei konsistenter Längeneinheit)
                        disp_len_unit = _infer_display_length_unit(params)  # mm/cm/m oder None
                        if disp_len_unit:
                            local_val = _convert_value(si_val, disp_len_unit, dim)
                            local_unit = _unit_label(disp_len_unit, dim)
                            st.success(f"≈ **{local_val:.6g} {local_unit}**")
                            st.caption(f"(SI: {si_val:.6g} {si_unit})")
                        else:
                            st.success(f"≈ **{si_val:.6g} {si_unit}**")

                        st.latex(res["formula_latex"])
                        if res.get("symbolic_latex"):
                            st.latex(res["symbolic_latex"])
                        with st.expander("Verwendete Werte"):
                            st.json(res["used_values"])

            if st.session_state.show_debug:
                st.caption(f"Intent: {st.session_state.panel_intent_name}")

        else:
            # Nur Symbol-/LLM-Fall
            with st.container(border=True):
                sym = st.session_state.last_best_symbol
                if sym and sym in FORMULAS:
                    disp, latex_tpl = FORMULAS[sym]
                    st.markdown(
                        f"<div style='font-size:1.4rem;font-weight:700;margin-bottom:0.25rem'>{disp}</div>",
                        unsafe_allow_html=True
                    )
                    st.latex(latex_tpl)
                elif sym:
                    st.markdown(
                        f"<div style='font-size:1.4rem;font-weight:700;margin-bottom:0.25rem'>Symbol: {sym}</div>",
                        unsafe_allow_html=True
                    )
                else:
                    st.info("Keine passende Formel gefunden. Bitte genauer beschreiben.")

            if st.session_state.show_debug and st.session_state.last_results is not None:
                st.write("Treffer (Regel/LLM):")
                st.json(st.session_state.last_results)

if __name__ == "__main__":
    main()