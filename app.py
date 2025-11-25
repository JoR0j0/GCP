import streamlit as st
import re 

# Titel
st.title("🧾 AR Tabband-Assistent")

# ===== Eingabe Variablen =====

st.markdown("## 1️⃣ Eingabe der Variablen (Zeilen)")

# Zeilenvariablen (Gesamt)
st.markdown("### 🧾 Tabelle 1: Gesamtverteilung")
zeilen_vars = st.text_area(
    "Bitte gib alle Variablen für die Zeilen ein:",
    value="SO_GENDER, SO_INTEREST_01"
)

# Zeilenvariablen (MW)
st.markdown("### 🧾 Tabelle 2: Mittelwerte")
mittelwert_vars = st.text_area(
    "Bitte gib alle Variablen für die Zeilen ein:",
    value=""
)

# Optional: Recodes für nicht-dichotome Variablen
with st.expander("⚙️ Optional: Recode-Befehle für Mittelwerte-Tabelle hinzufügen"):
    recode_vars = st.text_area("Variablen, die noch umkodiert werden sollen (z. B. BR_SYM_01, BR_SYM_02):")
    recode_regel = st.text_input("Recode-Regel (z. B. 1 THRU 2=1 / 3 THRU 5=0):", value="1 THRU 2=1 / 3 THRU 5=0")

# 🔽 Anleitung Zeilen
with st.expander("Ausfüllhilfe anzeigen"):
    st.image("images/pic_table0.png", caption="Beispielansichten: Zeilenvariablen in Tabelle 1 'Gesamt' oder Tabelle 2 'Mittelwerte'", use_container_width=True)

st.markdown("## 2️⃣ Spaltenstruktur (Splits)")

# Spaltenebenen
spalte1 = st.text_area("Spalten-Ebene 1 (z. B. MEASUREMENT):", value="TOTAL, MEASUREMENT")
spalte2 = st.text_area("Spalten-Ebene 2 (optional):", value="")
spalte3 = st.text_area("Spalten-Ebene 3 (optional):", value="")

# 🔽 Anleitung Spalten
with st.expander("Ausfüllhilfe anzeigen"):
    st.image("images/pic_table1.png", caption="Beispielansichten: Tabelle 1 'Gesamt' mit einer oder zwei Spaltenebenen", use_container_width=True)
    st.image("images/pic_table2.png", caption="Beispielansichten: Tabelle 2 'Mittelwerte' mit einer oder zwei Spaltenebenen", use_container_width=True)

# Kennzahlenoption
st.markdown("## 3️⃣ Gewünschte Kennzahlen 'Gesamt'")
kennzahl = st.radio("Welche Kennzahlen sollen angezeigt werden?", ["abs. Hfk. (n)", "rel. Hfk. (%)", "n und %"], index=2)

# Top2 optional
top2 = st.checkbox("Top2-Werte in Tabelle 1 'Gesamt' hinzufügen?", value=False)


if st.button("🎯 SPSS-Syntax erzeugen"):

    # Eingaben splitten
    zeilen = [v.strip() for v in re.split(r'[,\n;]+', zeilen_vars) if v.strip()]
    mittelwerte = [v.strip() for v in re.split(r'[,\n;]+', mittelwert_vars) if v.strip()]
    spalte1_vars = [v.strip() for v in re.split(r'[,\n;]+', spalte1) if v.strip()]
    spalte2_vars = [v.strip() for v in re.split(r'[,\n;]+', spalte2) if v.strip()]
    spalte3_vars = [v.strip() for v in re.split(r'[,\n;]+', spalte3) if v.strip()]

    # Auswahl Statistikblock
    if kennzahl == "abs. Hfk. (n)":
        stats = "[COUNT 'n' F40.0]"
    elif kennzahl == "rel. Hfk. (%)":
        stats = "[COLPCT.COUNT '%' PCT40.1]"
    else:
        stats = "[COUNT 'n' F40.0, COLPCT.COUNT '%' PCT40.1]"

    # Beginn SPSS-Syntax
    syntax = "\n\n* Variable TOTAL für Gesamtwerte erstellen.\n"
    syntax += "COMPUTE TOTAL = 1.\nVARIABLE LABELS TOTAL 'Gesamt'.\nEXECUTE."
    
    syntax += "\n\n* Tabelle mit Gesamtverteilung je Zeilenvariable.\n"
    syntax += "CTABLES\n"

    # VLABELS
    all_vars = zeilen + spalte1_vars + spalte2_vars + spalte3_vars
    syntax += "  /VLABELS VARIABLES=" + " ".join(all_vars) + "\n    DISPLAY=LABEL\n"

    # TABLE
    syntax += "  /TABLE "
    syntax += " + ".join([f"{v} [C]{stats}" for v in zeilen]) + "\n    BY "

    # SPALTENSTRUKTUR: verschachtelte Ebenen mit >
    split_blocks = []

    # Alle Kombinationen aus Ebene 1–3, verschachtelt mit >
    for s1 in spalte1_vars or [""]:
        for s2 in spalte2_vars or [""]:
            for s3 in spalte3_vars or [""]:
                combo = [s for s in [s1, s2, s3] if s]
                if combo:
                    block = " > ".join([f"{v} [C]" for v in combo])
                    split_blocks.append(block)

    # Alle Blöcke mit + verbinden (mehrere Spaltenkombinationen)
    syntax += " + ".join(split_blocks) + "\n"

    # Mit Top2-Werte ja/nein?
    if top2:
        top2_blocks = [f"  /CATEGORIES VARIABLES=\n    {var} [1, 2, SUBTOTAL='Top2', 3, 4, 5, OTHERNM] EMPTY=INCLUDE POSITION=AFTER\n" for var in zeilen]
        syntax += "".join(top2_blocks)
    else:
        syntax += "  /CATEGORIES VARIABLES=\n    " + " ".join(all_vars) + " ORDER=A KEY=VALUE EMPTY=INCLUDE\n"

    syntax += "  /CRITERIA CILEVEL=95.\n"
    #syntax += "  /CATEGORIES VARIABLES=" + " ".join(all_vars) + " ORDER=A KEY=VALUE EMPTY=INCLUDE\n"
    #syntax += "  /CRITERIA CILEVEL=95.\n"

    if recode_vars and recode_regel:
            recode_regel_cleaned = recode_regel.replace("/", ") (")  # von "1 THRU 2=1 / 3 THRU 5=0" zu "1,2=1) (3 THRU 5=0"
            recode_list = [v.strip() for v in re.split(r'[,\n;]+', recode_vars) if v.strip()]
            syntax += "\n\n* Recode-Befehle für Top2-Variablen.\n"
            for var in recode_list:
                syntax += f"RECODE {var} ({recode_regel_cleaned}) INTO {var}_neu.\n"

    # Optional: Mittelwerttabelle wenn Textfeld befüllt
    recode_mw_vars = []
    if recode_vars:
        recode_mw_vars = [v.strip() + "_neu" for v in re.split(r'[,\n;]+', recode_vars) if v.strip()]

    mittelwertquelle = recode_mw_vars if recode_mw_vars else mittelwerte
    if mittelwertquelle:
        all_mw_vars = mittelwertquelle + spalte1_vars + spalte2_vars + spalte3_vars
        syntax += "\n\n* Tabelle mit Mittelwerten je Zeilenvariable.\n"
        syntax += "CTABLES\n"
        syntax += "  /VLABELS VARIABLES=\n    " + " ".join(all_mw_vars) + "\n    DISPLAY=BOTH\n"
        syntax += "  /TABLE\n    " + " + ".join([f"{v} [S][MEAN]" for v in mittelwertquelle]) + "\n    BY "
        syntax += " + ".join(split_blocks) + "\n"
        syntax += "  /CRITERIA CILEVEL=95.\n"

    # Ausgabe
    st.markdown("## 🧾 Ergebnis: SPSS-Syntax")
    st.code(syntax, language="spss")