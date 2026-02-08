import streamlit as st
import pandas as pd
import sqlite3
import plotly.graph_objects as go
from datetime import date

# Datenbank verbinden
conn = sqlite3.connect("daten.db", check_same_thread=False)
c = conn.cursor()

# Tabelle erstellen (falls nicht vorhanden)
c.execute("""
CREATE TABLE IF NOT EXISTS lieferungen (
    datum TEXT,
    quelle TEXT,
    ziel TEXT,
    menge REAL
)
""")
conn.commit()

st.title("Liefer-Dashboard")

# --- Eingabeformular ---
st.header("Neue Lieferung erfassen")

with st.form("eingabe_form"):
    datum = st.date_input("Datum", value=date.today())
    quelle = st.text_input("Quelle")
    ziel = st.text_input("Ziel")
    menge = st.number_input("Menge", min_value=0.0)
    submitted = st.form_submit_button("Speichern")

    if submitted:
        c.execute("INSERT INTO lieferungen VALUES (?, ?, ?, ?)",
                  (str(datum), quelle, ziel, menge))
        conn.commit()
        st.success("Gespeichert!")

# --- Daten laden ---
df = pd.read_sql("SELECT * FROM lieferungen", conn)

if not df.empty:
    df["datum"] = pd.to_datetime(df["datum"])

    st.header("Kennzahlen")

    heute = df[df["datum"] == pd.Timestamp(date.today())]["menge"].sum()
    monat = df[df["datum"].dt.month == date.today().month]["menge"].sum()

    st.write(f"**Heute geliefert:** {heute}")
    st.write(f"**Monatssumme:** {monat}")

    # --- Sankey ---
    st.header("Sankey Diagramm")

    labels = list(pd.concat([df["quelle"], df["ziel"]]).unique())
    label_dict = {k: v for v, k in enumerate(labels)}

    source = df["quelle"].map(label_dict)
    target = df["ziel"].map(label_dict)
    value = df["menge"]

    fig = go.Figure(go.Sankey(
        node=dict(label=labels),
        link=dict(source=source, target=target, value=value)
    ))

    st.plotly_chart(fig)

    # --- Tagesübersicht ---
    st.header("Tagesübersicht")
    tages_summe = df.groupby("datum")["menge"].sum()
    st.bar_chart(tages_summe)
