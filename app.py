import pandas as pd
import streamlit as st


def trapezoid(x, a, b, c, d):
    if x < a or x > d:
        return 0
    elif b <= x <= c:
        return 1
    elif a <= x < b:
        return (x - a) / (b - a) if b != a else 1
    return (d - x) / (d - c) if d != c else 1


def triangle(x, a, b, c):
    if x < a or x > c:
        return 0
    elif x == b:
        return 1
    elif x < b:
        return (x - a) / (b - a)
    return (c - x) / (c - b)


def fuzzy_deadline(x):
    return {"dekat": trapezoid(x, 0, 0, 2, 4),
            "sedang": triangle(x, 2, 5, 8),
            "jauh": trapezoid(x, 6, 9, 14, 14)}


def fuzzy_kesulitan(x):
    return {"mudah": trapezoid(x, 1, 1, 3, 5),
            "sedang": triangle(x, 3, 5, 7),
            "sulit": trapezoid(x, 5, 7, 10, 10)}


def hitung_prioritas(deadline, kesulitan):
    d = fuzzy_deadline(deadline)
    k = fuzzy_kesulitan(kesulitan)
    # Konsekuen hasil training dari Colab (urutan: dekat, sedang, jauh x mudah, sedang, sulit).
    # Kalau Colab dilatih ulang, salin angka "Konsekuen optimal" ke sini.
    konsekuen = [65.51, 100, 94.68, 55.34, 61.13, 74.58, 23.32, 33.42, 48.23]
    alpha = [(x, y) for x in (d["dekat"], d["sedang"], d["jauh"])
             for y in (k["mudah"], k["sedang"], k["sulit"])]
    rules = [(x, y, z) for (x, y), z in zip(alpha, konsekuen)]
    pembilang = sum(min(a, b) * z for a, b, z in rules)
    penyebut = sum(min(a, b) for a, b, _ in rules)
    return None if penyebut == 0 else pembilang / penyebut


def kategori(nilai):
    if nilai < 40:
        return "RENDAH"
    elif nilai < 75:
        return "SEDANG"
    return "TINGGI"


st.set_page_config(page_title="Prioritas Tugas Mahasiswa", page_icon="📚")
st.title("Tugas mana yang dikerjakan dulu?")
st.write("Isi tugasmu di tabel. Tambah baris untuk tugas berikutnya. "
         "Deadline 0–14 hari, kesulitan 1–10.")

contoh = pd.DataFrame([
    {"Tugas": "Tugas Besar KCB", "Deadline (hari)": 3, "Kesulitan": 6},
    {"Tugas": "Tugas Basis Data", "Deadline (hari)": 5, "Kesulitan": 5},
    {"Tugas": "Laporan Praktikum", "Deadline (hari)": 10, "Kesulitan": 3},
])
isian = st.data_editor(
    contoh, num_rows="dynamic", hide_index=True, width="stretch",
    column_config={
        "Deadline (hari)": st.column_config.NumberColumn(min_value=0, max_value=14),
        "Kesulitan": st.column_config.NumberColumn(min_value=1, max_value=10),
    },
)

lengkap = isian.dropna()
if lengkap.empty:
    st.info("Isi nama, deadline, dan kesulitan minimal satu tugas.")
else:
    hasil = lengkap.copy()
    hasil["Nilai"] = [round(hitung_prioritas(d, k), 2)
                      for d, k in zip(hasil["Deadline (hari)"], hasil["Kesulitan"])]
    hasil["Prioritas"] = hasil["Nilai"].apply(kategori)
    hasil = hasil.sort_values(["Nilai", "Deadline (hari)"], ascending=[False, True])
    hasil.insert(0, "Urutan", range(1, len(hasil) + 1))
    st.subheader("Urutan pengerjaan")
    st.dataframe(hasil, hide_index=True, width="stretch")
    st.success(f"Kerjakan dulu: {hasil.iloc[0]['Tugas']}")
    if len(lengkap) < len(isian):
        st.warning("Ada baris yang belum lengkap, jadi belum dihitung.")
