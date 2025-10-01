import re

# (regex, symbol, reason)
RULES = [
    (r"\b(fläche|rechteck|fläche berechnen|mal nehmen|skalierung)\b", "×", "Multiplikation – Flächen/Skalierung"),
    (r"\b(grenzwert|limes|gegen\s+0|x→0|x -> 0)\b", "lim", "Grenzwert / Limes"),
    (r"\b(ableitung|differenzieren|steigung)\b", "d/dx", "Ableitung nach x"),
    (r"\b(integral|fläche unter der kurve|aufleiten)\b", "∫", "Integral"),
    (r"\b(gleichung lösen|gleichheit|ist gleich)\b", "=", "Gleichheitszeichen"),
    (r"\b(ungleich|nicht gleich)\b", "≠", "Ungleich"),
    (r"\b(kleiner gleich|höchstens|maximal)\b", "≤", "Kleiner-gleich"),
    (r"\b(größer gleich|mindestens|minimal)\b", "≥", "Größer-gleich"),
    (r"\b(vereinigung|mengen vereinigen)\b", "∪", "Vereinigung von Mengen"),
    (r"\b(durchschnitt|schnittmenge)\b", "∩", "Schnittmenge"),
    (r"\b(proportional|∝)\b", "∝", "Proportionalität"),

    # Geometrie (basierend auf den keywords_any aus der YAML-Datei)
    (r"\b(flaeche|rechteck|laenge|breite)\b", "A_Rechteck", "Fläche Rechteck"),
    (r"\b(umfang|rechteck|laenge|breite)\b", "U_Rechteck", "Umfang Rechteck"),
    (r"\b(flaeche|quadrat|seite)\b", "A_Quadrat", "Fläche Quadrat"),
    (r"\b(umfang|quadrat|seite)\b", "U_Quadrat", "Umfang Quadrat"),
    (r"\b(flaeche|dreieck|grundseite|hoehe)\b", "A_Dreieck", "Fläche Dreieck"),
    (r"\b(umfang|dreieck|seite)\b", "U_Dreieck", "Umfang Dreieck"),
    (r"\b(pythagoras|dreieck|rechtwinklig)\b", "Pythagoras", "Satz des Pythagoras"),
    (r"\b(flaeche|kreis|radius)\b", "A_Kreis", "Fläche Kreis"),
    (r"\b(umfang|kreis|radius)\b", "U_Kreis", "Umfang Kreis"),
    (r"\b(volumen|wuerfel|seite)\b", "V_Wuerfel", "Volumen Würfel"),
    (r"\b(volumen|quader|laenge|breite|hoehe)\b", "V_Quader", "Volumen Quader"),
    (r"\b(volumen|zylinder|radius|hoehe)\b", "V_Zylinder", "Volumen Zylinder"),
    (r"\b(volumen|kegel|radius|hoehe)\b", "V_Kegel", "Volumen Kegel"),
    (r"\b(volumen|kugel|radius)\b", "V_Kugel", "Volumen Kugel"),

    # Algebra
    (r"\b(binomische|formel|plus)\b", "Binom_1", "Erste binomische Formel"),
    (r"\b(binomische|formel|minus)\b", "Binom_2", "Zweite binomische Formel"),
    (r"\b(binomische|formel|differenz)\b", "Binom_3", "Dritte binomische Formel"),
    (r"\b(quadratisch|gleichung|mitternachtsformel)\b", "Quadrat_Gleichung", "Quadratische Gleichung"),
    (r"\b(logarithmus|gesetze|log)\b", "Log_Gesetze", "Logarithmengesetze"),

    # Trigonometrie
    (r"\b(sinus|sin|winkel|dreieck)\b", "sin_def", "Sinus Definition"),
    (r"\b(cosinus|cos|winkel|dreieck)\b", "cos_def", "Cosinus Definition"),
    (r"\b(tangens|tan|winkel|dreieck)\b", "tan_def", "Tangens Definition"),
    (r"\b(trigonometrie|identitaet|sin|cos)\b", "Trig_Ident", "Trigonometrische Identität"),

    # Analysis
    (r"\b(ableitung|potenz|x)\b", "Ableitung_Potenz", "Ableitung Potenz"),
    (r"\b(ableitung|sinus|sin)\b", "Ableitung_Sin", "Ableitung Sinus"),
    (r"\b(ableitung|cosinus|cos)\b", "Ableitung Cosinus", "Ableitung Cosinus"),
    (r"\b(integral|potenz|x)\b", "Integral_Potenz", "Integral Potenz"),
    (r"\b(integral|sinus|sin)\b", "Integral_Sin", "Integral Sinus"),
    (r"\b(integral|cosinus|cos)\b", "Integral Cosinus", "Integral Cosinus"),

    #Wahrscheinlichkeit
    (r"\b(wahrscheinlichkeit|ereignis|anzahl)\b", "P_Ereignis", "Wahrscheinlichkeit eines Ereignisses"),

    #Mengenlehre
    (r"\b(vereinigung|A ∪ B)\b", "Vereinigung", "Vereinigung von Mengen"),
    (r"\b(schnittmenge|A ∩ B)\b", "Schnittmenge", "Schnittmenge von Mengen"),
]

def suggest_by_rules(text: str):
    t = text.lower()
    out = []
    for pattern, symbol, reason in RULES:
        if re.search(pattern, t):
            out.append({"symbol": symbol, "reason": reason, "source": "rule", "confidence": 0.6})
    # dedupe by symbol
    seen = set()
    uniq = []
    for item in out:
        if item["symbol"] not in seen:
            seen.add(item["symbol"])
            uniq.append(item)
    return uniq