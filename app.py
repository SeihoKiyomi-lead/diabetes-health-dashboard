import textwrap
from pathlib import Path

import altair as alt
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from config import *
from data_utils import load_data, apply_filters, fmt_int, fmt_dec, fmt_pct
from charts import style_fig, question, intro, bar_by_group, prevalence_table, factor_table

# -----------------------------------------------------------------------------
# Konfigurasi halaman dan identitas visual
# Biru = kelompok diabetes (mengikuti lingkaran biru simbol diabetes sedunia),
# abu-abu = pembanding. Warna aksen hanya dipakai untuk yang sedang dibahas.
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Indikator Diabetes · BRFSS 2015",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;650;700&display=swap');
    :root {{ color-scheme: dark; }}
    .stApp {{ background: {PAPER}; color: {INK}; font-family: Inter, "Segoe UI", sans-serif; }}
    [data-testid="stHeader"] {{ background: rgba(11,18,32,.94); }}
    [data-testid="stSidebar"] {{ background: {SURFACE}; border-right: 1px solid {RULE}; }}
    [data-testid="stSidebar"] > div:first-child {{ padding-top: 1.6rem; }}
    .block-container {{ max-width: 1320px; padding-top: 2.1rem; padding-bottom: 3.2rem; }}
    h1,h2,h3,h4 {{ color: #EAF1FA !important; -webkit-text-fill-color: #EAF1FA !important; font-family: Inter,"Segoe UI",sans-serif !important; letter-spacing: -.035em; font-weight: 650 !important; }}
    h1 {{ font-size: 2.15rem !important; line-height: 1.18 !important; }}
    h2 {{ font-size: 1.55rem !important; }}
    h3 {{ font-size: 1.22rem !important; margin-top: 1.8rem !important; }}
    h4 {{ font-size: 1.05rem !important; }}
    p,label,.stMarkdown,[data-testid="stCaptionContainer"] {{ color: {INK}; }}
    .lead {{ font-size: 1.02rem; line-height: 1.7; color: {MUTED}; max-width: 76ch; margin: .35rem 0 1.65rem 0; }}
    .stat-n {{ font-size: 3.9rem; line-height: 1; font-weight: 650; letter-spacing: -.055em; color: {ACCENT}; }}
    .stat-l {{ font-size: 1rem; color: {INK}; margin: .5rem 0 1.1rem 0; }}
    .stat-row {{ border-top: 1px solid {RULE}; padding: .7rem 0; color: {MUTED}; font-size: .94rem; }}
    .stat-row b {{ color: {INK}; font-weight: 650; }}
    .note {{ color: {MUTED} !important; font-size: .88rem; line-height: 1.6; max-width: 76ch; }}
    .finding {{ color: {INK}; font-size: .98rem; line-height: 1.7; max-width: 82ch; margin: 0 0 .8rem 0; padding-left: .9rem; border-left: 2px solid {ACCENT}; }}
    div[data-testid="stDataFrame"] {{ border: 1px solid {RULE}; border-radius: 10px; overflow: hidden; }}
    div[data-testid="stPlotlyChart"],div[data-testid="stVegaLiteChart"],div[data-testid="stArrowVegaLiteChart"] {{ background: {SURFACE}; border: 1px solid {RULE}; border-radius: 12px; padding: .45rem; }}
    .stButton > button,.stDownloadButton > button {{ border-radius: 8px; border: 1px solid {RULE}; min-height: 2.55rem; font-weight: 600; }}
    .stButton > button[kind="primary"] {{ background: {ACCENT}; color: #071321; border: 0; }}
    div[data-baseweb="select"] > div,div[data-baseweb="input"] > div {{ background: {SURFACE_ALT}; border-color: {RULE}; }}
    [data-testid="stTabs"] button {{ font-weight: 600; transition: color .18s ease, border-color .18s ease; }}
    hr {{ border-color: {RULE}; }}

    /* Navigasi sidebar: tampil sebagai daftar menu, bukan radio button. */
    [data-testid="stSidebar"] [role="radiogroup"] {{ gap: .28rem; }}
    [data-testid="stSidebar"] [role="radiogroup"] label {{
        border: 1px solid transparent; border-radius: 8px; padding: .48rem .62rem;
        margin: 0; transition: background .16s ease, border-color .16s ease, transform .16s ease;
    }}
    [data-testid="stSidebar"] [role="radiogroup"] label:hover {{
        background: rgba(85,183,232,.07); border-color: rgba(85,183,232,.16); transform: translateX(2px);
    }}
    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {{
        background: rgba(85,183,232,.12); border-color: rgba(85,183,232,.28);
    }}
    [data-testid="stSidebar"] [role="radiogroup"] label > div:first-child {{ display: none; }}
    [data-testid="stSidebar"] [role="radiogroup"] label p {{ font-weight: 550; }}

    /* Transisi singkat dan halus saat halaman dirender ulang. */
    @keyframes page-enter {{ from {{ opacity: 0; transform: translateY(5px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    .main .block-container {{ animation: page-enter .22s ease-out both; }}
    @media (prefers-reduced-motion: reduce) {{ .main .block-container {{ animation: none; }} * {{ transition-duration: .01ms !important; }} }}
    </style>
    """,
    unsafe_allow_html=True,
)


def _ver() -> tuple:
    parts = [int(p) for p in st.__version__.split(".")[:2] if p.isdigit()]
    return tuple(parts)


# Streamlit >= 1.50 memakai width="stretch"; versi lama memakai use_container_width.
STRETCH = {"width": "stretch"} if _ver() >= (1, 50) else {"use_container_width": True}

# Sembunyikan toolbar Plotly yang sering menutupi area grafik. Interaksi dasar
# seperti hover tetap tersedia; mode zoom/pan dapat diakses lewat sentuhan/seleksi bila diperlukan.
PLOTLY_CONFIG = {"displayModeBar": False, "displaylogo": False, "responsive": True, "scrollZoom": False}

def show_plotly(fig, **kwargs):
    st.plotly_chart(fig, config=PLOTLY_CONFIG, **STRETCH, **kwargs)


# -----------------------------------------------------------------------------
# Dataset dan utilitas dipisahkan dari alur tampilan.
df = load_data(DATA_PATH)
RAW_COLS = df.attrs["raw_cols"]
TOTAL = len(df)
BMI_MIN, BMI_MAX = int(df["BMI"].min()), int(df["BMI"].max())
AGE_OPTIONS = list(AGE_LABELS.values())
AGE_CODE = {label: code for code, label in AGE_LABELS.items()}
SEX_CODE = {label: code for code, label in SEX_LABELS.items()}

# -----------------------------------------------------------------------------
# Sidebar: navigasi dan filter
# -----------------------------------------------------------------------------
PAGES = ["Ringkasan", "Faktor risiko", "Eksplorasi data", "Visualisasi", "Kamus data"]

def reset_filters() -> None:
    st.session_state["f_age"] = (AGE_OPTIONS[0], AGE_OPTIONS[-1])
    st.session_state["f_sex"] = list(SEX_LABELS.values())
    st.session_state["f_bmi"] = (BMI_MIN, BMI_MAX)


with st.sidebar:
    st.markdown("### Indikator Diabetes")
    st.caption("Survei kesehatan BRFSS 2015, Amerika Serikat")
    page = st.radio("Halaman", PAGES, label_visibility="collapsed")
    st.divider()
    on_dictionary = page == "Kamus data"
    st.markdown("**Filter responden**")
    age_pick = st.select_slider(
        "Kelompok usia", options=AGE_OPTIONS, value=(AGE_OPTIONS[0], AGE_OPTIONS[-1]), key="f_age", disabled=on_dictionary,
        help="Rentang usia dalam tahun, mengikuti pengelompokan survei.",
    )
    sex_pick = st.multiselect("Jenis kelamin", list(SEX_LABELS.values()), default=list(SEX_LABELS.values()), key="f_sex", disabled=on_dictionary)
    bmi_pick = st.slider("Rentang BMI", BMI_MIN, BMI_MAX, value=(BMI_MIN, BMI_MAX), key="f_bmi", disabled=on_dictionary)
    st.button("Reset filter", on_click=reset_filters, disabled=on_dictionary)

filtered = apply_filters(
    df, AGE_CODE[age_pick[0]], AGE_CODE[age_pick[1]], tuple(SEX_CODE[s] for s in sex_pick), bmi_pick[0], bmi_pick[1]
)
N = len(filtered)
CASES = int(filtered["Diabetes_binary"].sum()) if N else 0

with st.sidebar:
    if not on_dictionary:
        st.caption(f"{fmt_int(N)} dari {fmt_int(TOTAL)} responden sesuai filter.")
    st.divider()
    st.caption(
        "Sumber: CDC BRFSS 2015, versi olahan Kaggle “Diabetes Health Indicators”. "
        "Dibuat untuk belajar dan eksplorasi data, bukan alat diagnosis."
    )


def stop_if_empty() -> None:
    if N == 0:
        st.warning(
            "Tidak ada responden yang cocok dengan kombinasi filter ini. "
            "Perlebar rentang usia atau BMI, pilih minimal satu jenis kelamin, atau klik Reset filter di sidebar."
        )
        st.stop()


# -----------------------------------------------------------------------------
# Halaman: Ringkasan
# -----------------------------------------------------------------------------
def page_ringkasan() -> None:
    intro(
        "Siapa yang melaporkan diabetes dalam survei BRFSS 2015?",
        "Survei kesehatan nasional Amerika Serikat ini mencatat usia, kebiasaan, dan kondisi kesehatan "
        "ratusan ribu orang dewasa, termasuk apakah mereka menderita diabetes. Halaman ini merangkum "
        f"{fmt_int(N)} responden yang sesuai dengan filter di sidebar.",
    )
    stop_if_empty()
    rate = CASES / N * 100
    avg_bmi = filtered["BMI"].mean()

    left, right = st.columns([2, 3], gap="large")
    with left:
        st.markdown(
            f"<div class='stat-n'>{fmt_pct(rate)}</div>"
            "<div class='stat-l'>responden melaporkan diabetes</div>"
            f"<div class='stat-row'><b>{fmt_int(CASES)}</b> dari {fmt_int(N)} responden</div>"
            f"<div class='stat-row'>BMI rata-rata <b>{fmt_dec(avg_bmi)}</b></div>",
            unsafe_allow_html=True,
        )
        if CASES:
            st.markdown(
                f"<p class='note' style='margin-top:.9rem'>Sekitar 1 dari {round(N / CASES)} responden "
                "melaporkan diabetes. Karena kelompoknya tidak seimbang, perbandingan di dashboard ini memakai "
                "persentase, bukan jumlah.</p>",
                unsafe_allow_html=True,
            )
    with right:
        question("Prevalensi diabetes menurut kelompok usia")
        fig, age_t = bar_by_group(filtered, "Usia", 340)
        show_plotly(fig)
        st.caption(
            "Persentase responden di tiap kelompok usia yang melaporkan diabetes. "
            f"Kelompok dengan kurang dari {MIN_N} responden tidak ditampilkan."
        )

    st.markdown("### Temuan utama")
    findings = []
    if len(age_t) >= 2:
        hi, lo = age_t.loc[age_t["pct"].idxmax()], age_t.loc[age_t["pct"].idxmin()]
        findings.append(
            f"Prevalensi paling tinggi ada pada kelompok usia {hi['Usia']} tahun ({fmt_pct(hi['pct'])}), "
            f"sedangkan pada kelompok {lo['Usia']} tahun hanya {fmt_pct(lo['pct'])}."
        )
    ft = factor_table(filtered)
    if not ft.empty:
        top = ft.loc[ft["gap"].abs().idxmax()]
        findings.append(
            f"Selisih terbesar antar-kondisi terlihat pada “{top['Faktor'].lower()}”: {fmt_pct(top['yes'])} dari "
            f"responden yang menjawab ya melaporkan diabetes, dibanding {fmt_pct(top['no'])} dari yang menjawab tidak."
        )
    bmi_t = prevalence_table(filtered, "Kategori BMI").set_index("Kategori BMI")
    if {BMI_LABELS[1], BMI_LABELS[3]}.issubset(bmi_t.index):
        findings.append(
            f"Pada responden dengan BMI obesitas, {fmt_pct(bmi_t.loc[BMI_LABELS[3], 'pct'])} melaporkan diabetes; "
            f"pada BMI normal {fmt_pct(bmi_t.loc[BMI_LABELS[1], 'pct'])}."
        )
    for line in findings:
        st.markdown(f"<p class='finding'>{line}</p>", unsafe_allow_html=True)
    st.markdown(
        "<p class='note'>Ini hubungan yang tampak dalam data survei, bukan bukti sebab-akibat. Rincian ada di "
        "halaman Faktor risiko.</p>",
        unsafe_allow_html=True,
    )

    with st.expander("Cara membaca dashboard ini"):
        st.markdown(
            "**Prevalensi** adalah persentase responden dalam suatu kelompok yang melaporkan diabetes. Angka ini "
            "lebih adil untuk membandingkan kelompok daripada jumlah mentah, karena ukuran kelompoknya berbeda-beda.\n\n"
            "**Filter** di sidebar berlaku untuk semua halaman kecuali Kamus data. Status diabetes sengaja tidak "
            "dijadikan filter global, sebab menyaring berdasarkan hasil akan membuat prevalensi tidak bermakna. "
            "Filter status tersedia di halaman Eksplorasi data.\n\n"
            "**Pengakuan sendiri.** Status diabetes dan kebiasaan hidup diisi responden sendiri lewat telepon, "
            "bukan hasil pemeriksaan laboratorium."
        )


# -----------------------------------------------------------------------------
# Halaman: Faktor risiko
# -----------------------------------------------------------------------------
def page_faktor() -> None:
    intro(
        "Kondisi apa yang lebih sering menyertai diabetes?",
        "Tiap baris membandingkan persentase yang melaporkan diabetes pada responden yang menjawab ya dan "
        "yang menjawab tidak. Semakin jauh jarak kedua titik, semakin kuat kaitannya dalam data ini. "
        "Kaitan bukan berarti penyebab.",
    )
    stop_if_empty()
    ft = factor_table(filtered)
    if ft.empty:
        st.info("Jumlah responden terlalu sedikit untuk membandingkan kondisi. Perlebar filter di sidebar.")
    else:
        question("Prevalensi diabetes menurut ada tidaknya kondisi", "Diurutkan dari selisih terbesar.")
        ft["Faktor"] = ft["Faktor"].map(lambda t: "<br>".join(textwrap.wrap(t, 30)))
        xs, ys = [], []
        for _, r in ft.iterrows():
            xs += [r["no"], r["yes"], None]
            ys += [r["Faktor"], r["Faktor"], None]
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color=RULE, width=3), hoverinfo="skip", showlegend=False))
        for key, name, color in [("no", "Tidak", BASE), ("yes", "Ya", ACCENT)]:
            n_key = "n_" + key
            fig.add_trace(
                go.Scatter(
                    x=ft[key], y=ft["Faktor"], mode="markers", name=name,
                    marker=dict(color=color, size=12, line=dict(color="white", width=1.5)),
                    customdata=np.stack([ft[key].map(fmt_pct), ft[n_key].map(fmt_int)], axis=-1),
                    hovertemplate="<b>%{y}</b><br>" + name.lower() + ": %{customdata[0]} melaporkan diabetes"
                                  "<br>dari %{customdata[1]} responden<extra></extra>",
                )
            )
        style_fig(fig, 80 + 48 * len(ft))
        fig.update_yaxes(autorange="reversed", showgrid=True)
        fig.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, title_text=""), margin=dict(l=210, r=24, t=30, b=4))
        fig.update_xaxes(ticksuffix="%", rangemode="tozero", showgrid=False, title_text="Responden yang melaporkan diabetes")
        show_plotly(fig)
        st.caption(
            "Titik biru di sebelah kiri titik abu-abu berarti kondisi itu lebih jarang ditemui pada penderita "
            "(misalnya aktivitas fisik, makan sayur). Tiap titik perlu ditafsirkan hati-hati karena bisa dipengaruhi "
            "faktor lain, terutama usia."
        )

    st.markdown("### Bandingkan menurut kelompok")
    options = ["Usia", "Kategori BMI", "Jenis kelamin", "Pendidikan", "Penghasilan", "Kesehatan umum"]
    choice = st.selectbox(
        "Kelompokkan responden berdasarkan", options,
        format_func=lambda c: {"Penghasilan": "Penghasilan rumah tangga per tahun", "Kesehatan umum": "Kesehatan umum (penilaian sendiri)"}.get(c, c),
    )
    question(f"Prevalensi diabetes menurut {choice.lower()}")
    fig, t = bar_by_group(filtered, choice, 360)
    show_plotly(fig)
    if len(t) >= 2:
        hi, lo = t.loc[t["pct"].idxmax()], t.loc[t["pct"].idxmin()]
        st.caption(
            f"Tertinggi pada kelompok “{hi[choice]}” ({fmt_pct(hi['pct'])}), terendah pada “{lo[choice]}” "
            f"({fmt_pct(lo['pct'])}). Kelompok dengan kurang dari {MIN_N} responden tidak ditampilkan."
        )


# -----------------------------------------------------------------------------
# Halaman: Eksplorasi data
# -----------------------------------------------------------------------------
@st.cache_data(show_spinner="Menyiapkan file CSV…")
def build_csv(age_lo, age_hi, sex_codes, bmi_lo, bmi_hi, status, cols) -> bytes:
    data = apply_filters(load_data(DATA_PATH), age_lo, age_hi, sex_codes, bmi_lo, bmi_hi)
    if status != "Semua":
        data = data[data["Status"] == status]
    return data[list(cols)].to_csv(index=False).encode("utf-8-sig")


def page_eksplorasi() -> None:
    intro(
        "Telusuri data mentah",
        "Lihat, saring, dan unduh baris data sesuai filter di sidebar. Nama kolom mengikuti dataset asli; "
        "artinya ada di halaman Kamus data.",
    )
    stop_if_empty()
    c1, c2 = st.columns([1, 2], gap="large")
    with c1:
        status = st.radio("Status diabetes", ["Semua", "Diabetes", "Tidak Diabetes"], horizontal=False)
    with c2:
        cols = st.multiselect("Kolom yang ditampilkan", RAW_COLS, default=RAW_COLS)
    if not cols:
        st.info("Pilih setidaknya satu kolom untuk menampilkan tabel.")
        st.stop()

    data = filtered if status == "Semua" else filtered[filtered["Status"] == status]
    if data.empty:
        st.info("Tidak ada baris untuk status ini pada filter yang aktif.")
        st.stop()

    c3, c4 = st.columns([1, 2], gap="large")
    with c3:
        size = st.select_slider("Jumlah baris ditampilkan", options=[100, 500, 1000, 5000], value=500)
    with c4:
        shuffle = st.toggle("Ambil baris secara acak", value=False, help="Jika mati, tabel menampilkan baris dari urutan awal file.")
    shown = data[cols].sample(min(size, len(data)), random_state=7) if shuffle else data[cols].head(size)
    st.caption(f"Menampilkan {fmt_int(len(shown))} dari {fmt_int(len(data))} baris.")
    st.dataframe(shown, hide_index=True, height=420, **STRETCH)

    csv_bytes = build_csv(
        AGE_CODE[age_pick[0]], AGE_CODE[age_pick[1]], tuple(SEX_CODE[s] for s in sex_pick),
        bmi_pick[0], bmi_pick[1], status, tuple(cols),
    )
    st.download_button(
        f"Unduh semua {fmt_int(len(data))} baris (CSV)", csv_bytes,
        file_name="diabetes_brfss2015_filtered.csv", mime="text/csv",
    )
    with st.expander("Ringkasan statistik kolom"):
        st.dataframe(data[cols].describe().T.round(2), **STRETCH)
    with st.expander("Ringkasan target dalam format JSON"):
        st.json({
            "target": "Diabetes_binary",
            "kelas_0_tidak_diabetes": int((df["Diabetes_binary"] == 0).sum()),
            "kelas_1_diabetes": int((df["Diabetes_binary"] == 1).sum()),
            "total_responden": TOTAL,
        })


# -----------------------------------------------------------------------------
# Halaman: Visualisasi (tujuh jenis grafik, tiap grafik menjawab satu pertanyaan)
# -----------------------------------------------------------------------------
def page_visualisasi() -> None:
    intro(
        "Tujuh cara melihat data yang sama",
        "Setiap grafik di bawah menjawab satu pertanyaan dan dibuat dengan library berbeda "
        "(Plotly, Matplotlib, Altair, Vega-Lite), sehingga bisa dibandingkan gaya dan interaktivitasnya.",
    )
    stop_if_empty()
    counts = filtered["Status"].value_counts().reindex(STATUS_ORDER, fill_value=0).rename_axis("Status").reset_index(name="Jumlah")
    age_counts = filtered.groupby(["Usia", "Status"], observed=True).size().reset_index(name="Jumlah")
    bmi_status = filtered.groupby("Status", observed=True)["BMI"].mean().reset_index().rename(columns={"BMI": "Rata-rata BMI"})
    bmi_age = filtered.groupby(["Usia", "Status"], observed=True)["BMI"].mean().reset_index()
    cat_orders = {"Usia": AGE_OPTIONS, "Status": STATUS_ORDER}

    tab1, tab2, tab3 = st.tabs(["Sebaran", "Perbandingan", "Lanjutan"])
    with tab1:
        left, right = st.columns(2, gap="large")
        with left:
            question("1. Berapa responden di tiap status?", "Grafik batang, Plotly")
            fig = px.bar(counts, x="Status", y="Jumlah", color="Status", text="Jumlah", color_discrete_map=COLORS)
            fig.update_traces(texttemplate="%{text:,}", textposition="outside", cliponaxis=False)
            style_fig(fig, 360).update_layout(showlegend=False, margin=dict(l=4, r=4, t=28, b=4))
            fig.update_yaxes(title_text="Jumlah responden")
            fig.update_xaxes(title_text="")
            show_plotly(fig)
        with right:
            question("2. Bagaimana sebaran BMI pada tiap status?", "Histogram, Matplotlib")
            fig_m, ax = plt.subplots(figsize=(6, 3.8))
            fig_m.patch.set_alpha(0)
            ax.set_facecolor("none")
            bins = np.arange(12, 72, 2)
            for label in STATUS_ORDER:
                sub = filtered.loc[filtered["Status"] == label, "BMI"]
                if not sub.empty:
                    ax.hist(sub, bins=bins, density=True, alpha=.7, color=COLORS[label], label=label, edgecolor="white", linewidth=.6)
            ax.set_xlabel("BMI", color=INK, fontsize=12)
            ax.set_ylabel("Proporsi dalam kelompok", color=INK, fontsize=12)
            ax.tick_params(colors=MUTED, labelsize=11)
            for side in ("top", "right"):
                ax.spines[side].set_visible(False)
            for side in ("left", "bottom"):
                ax.spines[side].set_color(RULE)
            ax.grid(axis="y", color=GRID)
            ax.set_axisbelow(True)
            ax.legend(frameon=False, labelcolor=INK, fontsize=11)
            fig_m.tight_layout()
            st.pyplot(fig_m, **STRETCH)
            plt.close(fig_m)
        st.caption(
            "Histogram memakai proporsi, bukan jumlah, agar dua kelompok yang ukurannya jauh berbeda bisa "
            "dibandingkan bentuknya. Sumbu dibatasi pada BMI 12–70."
        )

    with tab2:
        left, right = st.columns(2, gap="large")
        with left:
            question("3. Bagaimana rata-rata BMI berubah menurut usia?", "Grafik garis, Plotly")
            fig = px.line(bmi_age, x="Usia", y="BMI", color="Status", markers=True, color_discrete_map=COLORS, category_orders=cat_orders)
            style_fig(fig, 360)
            fig.update_yaxes(title_text="Rata-rata BMI")
            fig.update_xaxes(title_text="Kelompok usia")
            show_plotly(fig)
        with right:
            question("4. Berapa responden di tiap kelompok usia?", "Grafik area bertumpuk, Plotly")
            fig = px.area(age_counts, x="Usia", y="Jumlah", color="Status", color_discrete_map=COLORS, category_orders=cat_orders)
            style_fig(fig, 360)
            fig.update_yaxes(title_text="Jumlah responden")
            fig.update_xaxes(title_text="Kelompok usia")
            show_plotly(fig)
        question("5. Seberapa beda rata-rata BMI antar status?", "Grafik batang, Altair")
        alt_chart = (
            alt.Chart(bmi_status)
            .mark_bar(size=70)
            .encode(
                x=alt.X("Status:N", title=None, sort=STATUS_ORDER, axis=alt.Axis(labelAngle=0)),
                y=alt.Y("Rata-rata BMI:Q", title="Rata-rata BMI"),
                color=alt.Color("Status:N", scale=alt.Scale(domain=STATUS_ORDER, range=[BASE, ACCENT]), legend=None),
                tooltip=[alt.Tooltip("Status:N"), alt.Tooltip("Rata-rata BMI:Q", format=".2f")],
            )
            .properties(height=280)
            .configure_view(strokeWidth=0)
            .configure_axis(labelColor=INK, titleColor=INK, gridColor=GRID, domainColor=RULE, tickColor=RULE)
        )
        st.altair_chart(alt_chart, **STRETCH)

    with tab3:
        question("6. Bagaimana prevalensi diabetes menurut kategori BMI?", "Grafik batang, Vega-Lite")
        bmi_cat = prevalence_table(filtered, "Kategori BMI").rename(columns={"Kategori BMI": "Kategori", "pct": "Prevalensi"})
        st.vega_lite_chart(
            bmi_cat[["Kategori", "Prevalensi", "n"]],
            {
                "mark": {"type": "bar", "color": ACCENT, "size": 60},
                "encoding": {
                    "x": {"field": "Kategori", "type": "nominal", "sort": BMI_LABELS, "title": None, "axis": {"labelAngle": 0}},
                    "y": {"field": "Prevalensi", "type": "quantitative", "title": "Melaporkan diabetes (%)"},
                    "tooltip": [
                        {"field": "Kategori", "type": "nominal"},
                        {"field": "Prevalensi", "type": "quantitative", "format": ".1f"},
                        {"field": "n", "type": "quantitative", "title": "Responden"},
                    ],
                },
                "height": 300,
                "config": {
                    "view": {"stroke": None},
                    "axis": {"labelColor": INK, "titleColor": INK, "gridColor": GRID, "domainColor": RULE, "tickColor": RULE},
                },
            },
            **STRETCH,
        )
        question("7. Berapa proporsi tiap status?", "Grafik donat, Plotly")
        fig = px.pie(counts, names="Status", values="Jumlah", hole=.6, color="Status", color_discrete_map=COLORS, category_orders={"Status": STATUS_ORDER})
        fig.update_traces(textinfo="label+percent", textfont_size=13, marker=dict(line=dict(color=PAPER, width=3)), sort=False)
        style_fig(fig, 340).update_layout(showlegend=False)
        show_plotly(fig)


# -----------------------------------------------------------------------------
# Halaman: Kamus data
# -----------------------------------------------------------------------------
def page_kamus() -> None:
    raw = df[RAW_COLS]
    intro(
        "Kamus data",
        f"Dataset ini berisi {fmt_int(TOTAL)} responden dan {len(RAW_COLS)} kolom, semuanya berupa angka. "
        f"Ada {fmt_int(int(raw.isna().sum().sum()))} nilai kosong. Tabel di bawah menjelaskan arti tiap kolom "
        "dan cara membaca kodenya.",
    )
    info = pd.DataFrame(DICTIONARY, columns=["Kolom", "Arti", "Cara membaca nilai"])
    info["Nilai unik"] = info["Kolom"].map(raw.nunique())
    st.dataframe(info, hide_index=True, height=640, **STRETCH)

    st.markdown("### Batasan yang perlu diingat")
    st.markdown(
        "<p class='finding'>Semua jawaban berasal dari wawancara telepon, jadi status diabetes dan kebiasaan hidup "
        "adalah pengakuan responden, bukan hasil pemeriksaan. Data diambil pada satu waktu (2015), sehingga bisa "
        "menunjukkan kaitan antar-variabel tetapi tidak bisa menunjukkan apa yang menyebabkan apa.</p>"
        "<p class='finding'>Kelompok diabetes hanya sekitar 14% dari seluruh responden. Hal ini perlu diperhatikan "
        "bila data dipakai untuk melatih model klasifikasi, karena model bisa tampak akurat hanya dengan menebak "
        "“tidak diabetes”.</p>"
        "<p class='finding'>Label usia, pendidikan, dan penghasilan di aplikasi ini diterjemahkan dari kode "
        "dokumentasi BRFSS 2015. Jika dipakai untuk laporan, cocokkan sekali lagi dengan codebook resminya.</p>",
        unsafe_allow_html=True,
    )


{
    "Ringkasan": page_ringkasan,
    "Faktor risiko": page_faktor,
    "Eksplorasi data": page_eksplorasi,
    "Visualisasi": page_visualisasi,
    "Kamus data": page_kamus,
}[page]()
