import base64
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from data_preprocessing import PLANET_COLUMNS, load_planets
from search_algorithms import binary_search, jump_search, linear_search


PROJECT_ROOT = Path(__file__).resolve().parent

st.set_page_config(page_title="AstroFind — Exoplanet Search", layout="wide")


def set_background(image_path: str, overlay_alpha: float = 0.68) -> None:
    image_file = PROJECT_ROOT / image_path
    if not image_file.is_file():
        st.warning(f"Gambar tidak ditemukan: {image_file}")
        return

    mime = "image/png" if image_file.suffix.lower() == ".png" else "image/jpeg"
    encoded = base64.b64encode(image_file.read_bytes()).decode("utf-8")
    st.markdown(
        f"""
        <style>
        .stApp {{
            background:
                linear-gradient(rgba(8, 12, 24, {overlay_alpha}), rgba(8, 12, 24, {overlay_alpha})),
                url("data:{mime};base64,{encoded}");
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
            background-attachment: fixed;
        }}
        h1 {{
            color: white;
            text-shadow: 2px 2px 8px rgba(0, 0, 0, 0.8);
        }}
        [data-testid="stSidebar"] > div:first-child {{
            background-color: rgba(15, 23, 42, 0.62);
            backdrop-filter: blur(8px);
        }}
        [data-testid="stMetric"] {{
            background-color: rgba(15, 23, 42, 0.72);
            border: 1px solid rgba(148, 163, 184, 0.25);
            padding: 12px 16px;
            border-radius: 10px;
        }}
        [data-testid="stVerticalBlock"].st-emotion-cache-13veo2x {{
            background-color: rgba(10, 15, 29, 0.72) !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


@st.cache_data(show_spinner="Memuat dan menyiapkan katalog planet...")
def get_planets() -> pd.DataFrame:
    return load_planets(PROJECT_ROOT / "data" / "planets.csv")


set_background("milkyway.jpg", overlay_alpha=0.25)

try:
    planets = get_planets()
except (FileNotFoundError, ValueError, pd.errors.ParserError) as error:
    st.error(f"Dataset tidak dapat dimuat: {error}")
    st.stop()

orbit_values = planets["pl_orbper"].dropna()
mass_values = planets["pl_bmasse"].dropna()
orbit_max = float(orbit_values.max())
mass_max = float(mass_values.max())

with st.sidebar:
    st.header("Filter Katalog")
    st.caption("Rentang periode orbit dan massa planet")

    orbit_from = st.number_input(
        "Orbit minimum (hari)",
        min_value=0.0,
        max_value=orbit_max,
        value=0.0,
        step=1.0,
        format="%.2f",
    )
    orbit_to = st.number_input(
        "Orbit maksimum (hari)",
        min_value=0.0,
        max_value=orbit_max,
        value=orbit_max,
        step=1.0,
        format="%.2f",
    )

    mass_from = st.number_input(
        "Massa minimum (Bumi)",
        min_value=0.0,
        max_value=mass_max,
        value=0.0,
        step=1.0,
        format="%.2f",
    )
    mass_to = st.number_input(
        "Massa maksimum (Bumi)",
        min_value=0.0,
        max_value=mass_max,
        value=mass_max,
        step=1.0,
        format="%.2f",
    )

    include_missing = st.checkbox("Sertakan nilai yang tidak tersedia", value=True)

orbit_matches = planets["pl_orbper"].between(orbit_from, orbit_to)
mass_matches = planets["pl_bmasse"].between(mass_from, mass_to)
if include_missing:
    orbit_matches |= planets["pl_orbper"].isna()
    mass_matches |= planets["pl_bmasse"].isna()
filtered_planets = planets.loc[orbit_matches & mass_matches].copy()

with st.sidebar:
    st.divider()
    st.metric("Total planet", f"{len(planets):,}")
    st.metric("Planet lolos filter", f"{len(filtered_planets):,}")

st.title("AstroFind")
st.caption(
    "Pencarian katalog eksoplanet dengan Binary Search, Jump Search, dan Sequential Search"
)

with st.container(border=True):
    with st.form("planet_search", clear_on_submit=False):
        search_column, button_column = st.columns([5, 1])
        with search_column:
            target_input = st.text_input(
                "Cari Planet",
                placeholder="Masukkan nama planet...",
                key="target_input",
            )
        with button_column:
            st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
            submitted = st.form_submit_button("CARI", use_container_width=True)

if submitted:
    st.session_state["search_target"] = target_input.strip()

search_target = st.session_state.get("search_target", "")
has_search = bool(search_target)
if has_search:
    filtered_names = filtered_planets["kunci"].tolist()
    linear_index, linear_comparisons, linear_time = linear_search(
        filtered_names, search_target
    )
    binary_index, binary_comparisons, binary_time, binary_trace = binary_search(
        filtered_names, search_target, record_steps=True
    )
    jump_index, jump_comparisons, jump_time, jump_trace = jump_search(
        filtered_names, search_target, record_steps=True
    )
else:
    linear_index = binary_index = jump_index = -1
    linear_comparisons = binary_comparisons = jump_comparisons = 0
    linear_time = binary_time = jump_time = 0.0
    binary_trace = []
    jump_trace = []

with st.container(border=True):
    st.subheader("Perbandingan Pencarian")
    if not has_search:
        st.caption("Metrik algoritma akan muncul setelah pencarian.")
    else:
        st.caption(f"Target: {search_target}")
        if binary_index >= 0:
            st.success("Status: Ditemukan")
        else:
            st.warning("Status: Tidak ditemukan pada katalog dengan filter aktif")
        algorithm_columns = st.columns(3)
        with algorithm_columns[0]:
            st.markdown("**Binary Search**")
            st.metric("Perbandingan", f"{binary_comparisons:,}")
            st.metric("Waktu pencarian", f"{binary_time:.5g} ms")
        with algorithm_columns[1]:
            st.markdown("**Jump Search**")
            st.metric("Perbandingan", f"{jump_comparisons:,}")
            st.metric("Waktu pencarian", f"{jump_time:.5g} ms")
        with algorithm_columns[2]:
            st.markdown("**Sequential Search**")
            st.metric("Perbandingan", f"{linear_comparisons:,}")
            st.metric("Waktu pencarian", f"{linear_time:.5g} ms")
        st.caption("Waktu preprocessing dan sorting tidak termasuk waktu pencarian.")

with st.container(border=True):
    st.subheader("Detail Informasi Planet")
    if not has_search:
        st.info("Masukkan nama planet, lalu tekan CARI.")
    elif binary_index < 0:
        st.warning("Planet tidak ditemukan pada katalog dengan filter aktif.")
    else:
        planet = filtered_planets.iloc[binary_index]
        details = [
            ("Nama Planet", planet["pl_name"]),
            ("Hostname", planet["hostname"]),
            ("Metode Penemuan", planet["discoverymethod"]),
            ("Tahun Penemuan", planet["disc_year"]),
            ("Periode Orbit (hari)", planet["pl_orbper"]),
            ("Sumbu Semi-Mayor (AU)", planet["pl_orbsmax"]),
            ("Radius (Bumi)", planet["pl_rade"]),
            ("Massa (Bumi)", planet["pl_bmasse"]),
        ]
        for label, value in details:
            if pd.isna(value):
                display_value = "Tidak tersedia"
            elif label == "Tahun Penemuan":
                display_value = str(int(value))
            elif isinstance(value, float):
                display_value = f"{value:,.4g}"
            else:
                display_value = str(value)
            st.markdown(f"**{label}:** {display_value}")

with st.container(border=True):
    st.subheader("Jejak Langkah Binary Search")
    if has_search and binary_trace:
        trace_frame = pd.DataFrame(binary_trace)
        figure, axis = plt.subplots(figsize=(10, 3.6))
        axis.plot(trace_frame["Iterasi"], trace_frame["Indeks Kiri"], marker="o", label="Kiri")
        axis.plot(trace_frame["Iterasi"], trace_frame["Indeks Tengah"], marker="o", label="Tengah")
        axis.plot(trace_frame["Iterasi"], trace_frame["Indeks Kanan"], marker="o", label="Kanan")
        axis.set_xlabel("Iterasi")
        axis.set_ylabel("Indeks")
        axis.grid(True, alpha=0.3)
        axis.legend(ncol=3, loc="upper center")
        figure.tight_layout()
        st.pyplot(figure, clear_figure=True)
        plt.close(figure)
        st.dataframe(trace_frame, use_container_width=True, hide_index=True)
    elif has_search:
        st.info("Tidak ada langkah Binary Search karena target tidak ditemukan.")
    else:
        st.caption("Grafik batas kiri, tengah, dan kanan muncul setelah pencarian.")

with st.container(border=True):
    st.subheader("Jejak Langkah Jump Search")
    if has_search and jump_trace:
        jump_trace_frame = pd.DataFrame(jump_trace)
        jump_figure, jump_axis = plt.subplots(figsize=(10, 3.6))
        jump_axis.plot(
            jump_trace_frame["Iterasi"],
            jump_trace_frame["Indeks Diperiksa"],
            marker="o",
            label="Indeks Diperiksa",
        )
        if len(jump_trace_frame) <= 25:
            jump_axis.set_xticks(jump_trace_frame["Iterasi"])
        jump_axis.set_xlabel("Iterasi")
        jump_axis.set_ylabel("Indeks")
        jump_axis.set_title("Jejak Pencarian Jump Search")
        jump_axis.grid(True, alpha=0.3)
        jump_axis.legend()
        jump_figure.tight_layout()
        st.pyplot(jump_figure, clear_figure=True)
        plt.close(jump_figure)
        st.dataframe(jump_trace_frame, use_container_width=True, hide_index=True)
    elif has_search:
        st.info("Tidak ada langkah Jump Search karena target tidak ditemukan.")
    else:
        st.caption("Grafik indeks yang diperiksa Jump Search muncul setelah pencarian.")

with st.expander(f"Katalog tersaring ({len(filtered_planets):,} planet)"):
    catalog = filtered_planets[PLANET_COLUMNS].copy()
    st.dataframe(catalog, use_container_width=True, hide_index=True, height=360)
