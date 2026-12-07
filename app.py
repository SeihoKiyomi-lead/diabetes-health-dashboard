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
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');
    :root {{ color-scheme: light; }}
    .stApp {{
        background:
          radial-gradient(ellipse at 8% 6%, rgba(255,255,255,.94), transparent 32%),
          radial-gradient(ellipse at 88% 12%, rgba(116,158,166,.22), transparent 34%),
          radial-gradient(ellipse at 55% 92%, rgba(255,255,255,.58), transparent 38%),
          linear-gradient(135deg, #EAF0F4 0%, #DCE6ED 48%, #F4F7FA 100%);
        color: {INK}; font-family: 'DM Sans', sans-serif;
    }}
    .main {{ position:relative; }}
    .main::before {{ content:""; position:fixed; width:420px; height:420px; right:-150px; top:16%; border-radius:50%; pointer-events:none; z-index:0; background:radial-gradient(circle,rgba(255,255,255,.34),rgba(255,255,255,0) 68%); filter:blur(8px); }}
    .main .block-container {{ position:relative; z-index:1; }}
    [data-testid="stHeader"] {{ background: rgba(234,240,245,.78); backdrop-filter: blur(20px) saturate(150%); }}
    [data-testid="stToolbar"] {{ right: 1rem; }}
    [data-testid="stSidebar"] {{
        background:linear-gradient(155deg,rgba(255,255,255,.82),rgba(235,243,248,.62));
        backdrop-filter:blur(28px) saturate(145%); -webkit-backdrop-filter:blur(28px) saturate(145%);
        border-right:1px solid rgba(255,255,255,.82); box-shadow:8px 0 42px rgba(55,48,36,.075);
    }}
    [data-testid="stSidebar"] > div:first-child {{ padding-top: 1.4rem; }}
    .block-container {{ max-width: 1450px; padding-top: 2.65rem !important; padding-bottom: 4rem; }}
    [data-testid="stMainBlockContainer"] {{ padding-top: 2.65rem !important; }}
    h1,h2,h3,h4 {{ color: #292920 !important; -webkit-text-fill-color: #292920 !important; font-family: 'Playfair Display', Georgia, serif !important; letter-spacing: -.035em; font-weight: 600 !important; }}
    h1 {{ font-size: clamp(2.1rem, 4vw, 3.6rem) !important; line-height: 1.05 !important; }}
    h2 {{ font-size: 1.8rem !important; }} h3 {{ font-size: 1.38rem !important; margin-top: 1.6rem !important; }} h4 {{ font-size: 1.12rem !important; }}
    p,label,.stMarkdown,[data-testid="stCaptionContainer"] {{ color: {INK}; }}
    .brand-kicker {{ font-size:.68rem; letter-spacing:.24em; text-transform:uppercase; color:#607486; font-weight:750; margin-bottom:1rem; }}
    .lead {{ font-size:1rem; line-height:1.75; color:{MUTED}; max-width:78ch; margin:.7rem 0 1.8rem; }}
    .hero-panel {{ position:relative; overflow:hidden; background:linear-gradient(128deg,rgba(255,255,255,.86),rgba(246,250,253,.58) 48%,rgba(215,231,236,.54)); border:1px solid rgba(255,255,255,.96); border-radius:32px; padding:clamp(1.8rem,3.2vw,3rem); box-shadow:0 24px 70px rgba(48,72,91,.12),inset 0 1px 0 rgba(255,255,255,.98),inset 0 -1px 0 rgba(255,255,255,.42); backdrop-filter:blur(30px) saturate(165%); -webkit-backdrop-filter:blur(30px) saturate(165%); margin-bottom:1.8rem; }}
    .hero-panel::before {{ content:""; position:absolute; width:300px; height:300px; right:-105px; top:-165px; border-radius:50%; background:radial-gradient(circle,rgba(255,255,255,.92),rgba(255,255,255,0) 70%); pointer-events:none; }}
    .hero-panel::after {{ content:""; position:absolute; inset:0; border-radius:inherit; pointer-events:none; background:linear-gradient(115deg,rgba(255,255,255,.18),transparent 35%,rgba(255,255,255,.10)); }}
    .stat-n {{ font-size:3.8rem; line-height:1; font-weight:700; letter-spacing:-.06em; color:{ACCENT}; font-family:'DM Sans',sans-serif; }}
    .stat-l {{ font-size:.98rem; color:{INK}; margin:.55rem 0 1.1rem; }}
    .stat-row {{ border-top:1px solid {RULE}; padding:.7rem 0; color:{MUTED}; font-size:.92rem; }} .stat-row b {{ color:{INK}; font-weight:700; }}
    .note {{ color:{MUTED} !important; font-size:.86rem; line-height:1.65; max-width:80ch; }}
    .finding {{ color:{INK}; font-size:.96rem; line-height:1.7; max-width:84ch; margin:0 0 .8rem; padding:.85rem 1rem; border-left:3px solid {ACCENT}; background:rgba(255,255,255,.44); border-radius:0 14px 14px 0; }}
    div[data-testid="stVerticalBlockBorderWrapper"] {{ background:linear-gradient(145deg,rgba(255,255,255,.76),rgba(235,243,248,.48)); border:1px solid rgba(255,255,255,.94); border-radius:25px; box-shadow:0 18px 46px rgba(48,72,91,.075),inset 0 1px 0 rgba(255,255,255,.98); backdrop-filter:blur(22px) saturate(155%); -webkit-backdrop-filter:blur(22px) saturate(155%); }}
    div[data-testid="stMetric"] {{ background:linear-gradient(145deg,rgba(255,255,255,.82),rgba(231,241,246,.56)); border:1px solid rgba(255,255,255,.96); border-radius:22px; padding:1.05rem 1.1rem; box-shadow:0 14px 34px rgba(48,72,91,.075),inset 0 1px 0 rgba(255,255,255,.98); backdrop-filter:blur(20px) saturate(155%); transition:transform .28s ease,box-shadow .28s ease; }}
    div[data-testid="stMetric"]:hover {{ transform:translateY(-4px); box-shadow:0 18px 38px rgba(65,57,43,.11); }}
    div[data-testid="stDataFrame"],div[data-testid="stPlotlyChart"],div[data-testid="stVegaLiteChart"],div[data-testid="stArrowVegaLiteChart"] {{ background:linear-gradient(145deg,rgba(255,255,255,.86),rgba(239,246,250,.76)); border:1px solid rgba(255,255,255,.98); border-radius:24px; padding:.75rem; box-shadow:0 16px 40px rgba(48,72,91,.085),inset 0 1px 0 rgba(255,255,255,.98); backdrop-filter:blur(18px) saturate(145%); }}
    /* Cegah kanvas Vega-Lite melewati sisi kanan kartu glass akibat padding wrapper. */
    div[data-testid="stVegaLiteChart"] {{ box-sizing:border-box; width:100%; max-width:100%; overflow:hidden; }}
    div[data-testid="stVegaLiteChart"] > div, div[data-testid="stVegaLiteChart"] iframe {{ box-sizing:border-box; max-width:100% !important; }}
    /* Scroll horizontal khusus grafik prevalensi usia di halaman Ringkasan. */
    .st-key-summary_age_chart [data-testid="stPlotlyChart"] {{
        width: 100% !important;
        max-width: 100% !important;
        overflow-x: auto !important;
        overflow-y: hidden !important;
        scrollbar-width: thin;
        scrollbar-color: #78949A #E5EDF1;
    }}
    .st-key-summary_age_chart [data-testid="stPlotlyChart"] > div {{
        min-width: 920px !important;
    }}
    .st-key-summary_age_chart [data-testid="stPlotlyChart"] > div > div {{
        min-width: 920px !important;
    }}
    /* Button labels are explicitly styled: prevents invisible text on Streamlit primary buttons. */
    .stButton button,.stDownloadButton button,[data-testid="stBaseButton-primary"],[data-testid="stBaseButton-secondary"] {{ position:relative; overflow:hidden; border-radius:999px !important; min-height:2.8rem; padding:.55rem 1.25rem; font-weight:700 !important; letter-spacing:.01em; border:1px solid rgba(255,255,255,.88) !important; background:linear-gradient(135deg,rgba(255,255,255,.82),rgba(239,238,229,.62)) !important; color:#292920 !important; -webkit-text-fill-color:#292920 !important; box-shadow:0 7px 20px rgba(65,57,43,.07),inset 0 1px 0 rgba(255,255,255,.95); backdrop-filter:blur(16px); transition:transform .22s ease,box-shadow .22s ease,border-color .22s ease; }}
    .stButton button *, .stDownloadButton button *,[data-testid="stBaseButton-primary"] *,[data-testid="stBaseButton-secondary"] * {{ color:inherit !important; -webkit-text-fill-color:inherit !important; visibility:visible !important; opacity:1 !important; }}
    .stButton button:hover,.stDownloadButton button:hover,[data-testid="stBaseButton-primary"]:hover,[data-testid="stBaseButton-secondary"]:hover {{ transform:translateY(-2px); box-shadow:0 12px 26px rgba(65,57,43,.14); border-color:rgba(113,133,121,.55) !important; }}
    .stButton button:active,.stDownloadButton button:active {{ transform:translateY(0) scale(.985); }}
    .stButton button[kind="primary"],[data-testid="stBaseButton-primary"] {{ background:linear-gradient(135deg,#34372F,#252820) !important; color:#FFFFFF !important; -webkit-text-fill-color:#FFFFFF !important; border:1px solid rgba(255,255,255,.28) !important; box-shadow:0 10px 25px rgba(37,40,32,.22),inset 0 1px 0 rgba(255,255,255,.16); }}
    .stButton button[kind="primary"] *,[data-testid="stBaseButton-primary"] * {{ color:#FFFFFF !important; -webkit-text-fill-color:#FFFFFF !important; }}
    /* Paksa kontrol BaseWeb tetap terang meskipun tema Streamlit Cloud berbeda. */
    div[data-baseweb="select"] > div,
    div[data-baseweb="input"] > div,
    div[data-baseweb="select"] [role="combobox"] {{
        background: #F8FBFD !important;
        background-color: #F8FBFD !important;
        color: #293840 !important;
        border: 1px solid #D3DEE5 !important;
        border-radius: 12px !important;
        box-shadow: inset 0 1px 2px rgba(48,72,91,.035) !important;
    }}
    div[data-baseweb="select"] input,
    div[data-baseweb="select"] [data-testid="stMarkdownContainer"],
    div[data-baseweb="select"] span,
    div[data-baseweb="input"] input {{
        color: #293840 !important;
        -webkit-text-fill-color: #293840 !important;
    }}
    div[data-baseweb="popover"] [role="listbox"],
    div[data-baseweb="popover"] [role="option"] {{
        background-color: #FFFFFF !important;
        color: #293840 !important;
    }}
    div[data-baseweb="popover"] [role="option"]:hover {{
        background-color: #EAF1F5 !important;
    }}
    [data-testid="stAlert"] {{ border:1px solid rgba(255,255,255,.82); border-radius:18px; background:rgba(255,255,255,.48); backdrop-filter:blur(16px); }}
    [data-testid="stTabs"] button {{ font-weight:650; transition:all .2s ease; }}
    [data-testid="stTabs"] button[aria-selected="true"] {{ color:{ACCENT}; }}
    hr {{ border-color:{RULE}; }}
    [data-testid="stSidebar"] [role="radiogroup"] {{ gap:.3rem; }}
    [data-testid="stSidebar"] [role="radiogroup"] label {{ border:1px solid transparent; border-radius:999px; padding:.52rem .75rem; margin:0; transition:all .2s ease; }}
    [data-testid="stSidebar"] [role="radiogroup"] label:hover {{ background:rgba(113,133,121,.10); border-color:rgba(113,133,121,.22); transform:translateX(3px); }}
    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {{ background:linear-gradient(135deg,#315B60,#263F50); border-color:rgba(255,255,255,.6); color:#FFFFFF; box-shadow:0 8px 20px rgba(38,63,80,.20),inset 0 1px 0 rgba(255,255,255,.18); }}
    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p {{ color:#FFFFFF !important; }}
    [data-testid="stSidebar"] [role="radiogroup"] label > div:first-child {{ display:none; }}
    [data-testid="stSidebar"] [role="radiogroup"] label p {{ font-weight:600; }}
    @keyframes rise-in {{ from {{ opacity:0; transform:translateY(18px); filter:blur(3px); }} to {{ opacity:1; transform:translateY(0); filter:blur(0); }} }}
    .main .block-container {{ animation:rise-in .65s cubic-bezier(.2,.7,.2,1) both; }}
    .main .block-container [data-testid="stVerticalBlock"] > div {{ animation:rise-in .55s ease both; }}
    .main .block-container [data-testid="stVerticalBlock"] > div:nth-child(2) {{ animation-delay:.05s; }}
    .main .block-container [data-testid="stVerticalBlock"] > div:nth-child(3) {{ animation-delay:.10s; }}
    .main .block-container [data-testid="stVerticalBlock"] > div:nth-child(4) {{ animation-delay:.15s; }}
    .main .block-container [data-testid="stVerticalBlock"] > div:nth-child(5) {{ animation-delay:.20s; }}
    @supports (animation-timeline: view()) {{
      .main .block-container [data-testid="stPlotlyChart"],.main .block-container [data-testid="stDataFrame"],.main .block-container .finding {{
        animation:rise-in linear both; animation-timeline:view(); animation-range:entry 0% entry 35%;
      }}
    }}
    @media (prefers-reduced-motion: reduce) {{ *,*::before,*::after {{ animation:none !important; transition:none !important; }} }}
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
PAGES = ["Ringkasan", "Faktor risiko", "Eksplorasi data", "Visualisasi", "Machine Learning", "Laporan", "Kamus data"]

def reset_filters() -> None:
    st.session_state["f_age"] = (AGE_OPTIONS[0], AGE_OPTIONS[-1])
    st.session_state["f_sex"] = list(SEX_LABELS.values())
    st.session_state["f_bmi"] = (BMI_MIN, BMI_MAX)


with st.sidebar:
    st.markdown("### D·Health Studio")
    st.caption("DIABETES INDICATORS · BRFSS 2015")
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
    st.caption(
        "Disusun oleh: Ulfatun Nisya, Elza Syakinah, Diva Handika Noval. "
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
        # Lebar kanvas dibuat lebih besar dari kolom agar pengguna dapat
        # menggeser grafik ke kanan/kiri tanpa memotong label kategori.
        fig.update_layout(width=980, autosize=False)
        fig.update_xaxes(automargin=True, tickangle=0)
        with st.container(key="summary_age_chart"):
            if _ver() >= (1, 50):
                st.plotly_chart(
                    fig,
                    config={**PLOTLY_CONFIG, "responsive": False},
                    width=980,
                )
            else:
                st.plotly_chart(
                    fig,
                    config={**PLOTLY_CONFIG, "responsive": False},
                    use_container_width=False,
                )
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
            .configure_view(fill="transparent", stroke=None)
            .configure(background="transparent")
            .configure_axis(labelColor=INK, titleColor=INK, gridColor=GRID, domainColor=RULE, tickColor=RULE)
        )
        st.altair_chart(alt_chart, theme=None, **STRETCH)

    
    with tab3:
        question("6. Bagaimana prevalensi diabetes menurut kategori BMI?", "Grafik batang, Vega-Lite")

        bmi_cat = prevalence_table(filtered, "Kategori BMI").rename(
            columns={"Kategori BMI": "Kategori", "pct": "Prevalensi"}
        )

        st.vega_lite_chart(
            bmi_cat[["Kategori", "Prevalensi", "n"]],
            {
                "width": "container",
                "height": 300,
                "mark": {"type": "bar", "color": ACCENT, "size": 60},
                "encoding": {
                    "x": {
                        "field": "Kategori",
                        "type": "nominal",
                        "sort": BMI_LABELS,
                        "title": None,
                        "axis": {"labelAngle": 0}
                    },
                    "y": {
                        "field": "Prevalensi",
                        "type": "quantitative",
                        "title": "Melaporkan diabetes (%)"
                    },
                    "tooltip": [
                        {"field": "Kategori", "type": "nominal"},
                        {"field": "Prevalensi", "type": "quantitative", "format": ".1f"},
                        {"field": "n", "type": "quantitative", "title": "Responden"}
                    ]
                },
                "background": "transparent",
                "config": {
                    "view": {"fill": "transparent", "stroke": None},
                    "axis": {
                        "labelColor": INK,
                        "titleColor": INK,
                        "gridColor": GRID,
                        "domainColor": RULE,
                        "tickColor": RULE
                    }
                }
            },
            theme=None,
            **STRETCH,
        )

        question("7. Berapa proporsi tiap status?", "Grafik donat, Plotly")

        fig = px.pie(
            counts,
            names="Status",
            values="Jumlah",
            hole=0.5,
            color="Status",
            color_discrete_map=COLORS,
            category_orders={"Status": STATUS_ORDER}
        )

        fig.update_traces(
            textinfo="label+percent",
            textfont_size=13,
            marker=dict(line=dict(color=PAPER, width=3)),
            sort=False,
            domain=dict(x=[0.16, 0.84], y=[0.16, 0.84])
        )

        style_fig(fig, 260).update_layout(
            showlegend=False,
            margin=dict(l=8, r=8, t=8, b=8),
            autosize=True
        )

        show_plotly(fig)




# -----------------------------------------------------------------------------
# Halaman: Machine Learning (Random Forest)
# -----------------------------------------------------------------------------
@st.cache_data(show_spinner="Melatih model Random Forest…")
def cached_model(sample_size: int, n_estimators: int, test_size: float):
    from ml_utils import train_random_forest
    return train_random_forest(load_data(DATA_PATH), sample_size, n_estimators, test_size)


def page_machine_learning() -> None:
    intro(
        "Bisakah indikator kesehatan memprediksi diabetes?",
        "Eksperimen klasifikasi menggunakan Random Forest pada indikator kesehatan BRFSS 2015. "
        "Model ini untuk pembelajaran dan evaluasi data, bukan alat diagnosis atau prediksi kondisi seseorang.",
    )
    c1, c2, c3 = st.columns(3, gap="large")
    with c1:
        sample_size = st.selectbox("Jumlah sampel", [10000, 20000, 30000, 50000, 75000], index=1)
    with c2:
        trees = st.selectbox("Jumlah pohon", [100, 150, 200, 300], index=1)
    with c3:
        test_size = st.selectbox("Data pengujian", [0.2, 0.25, 0.3], index=1, format_func=lambda x: f"{int(x*100)}%")
    if st.button("Latih dan evaluasi model", type="primary"):
        st.session_state["ml_result"] = cached_model(sample_size, trees, test_size)
        st.session_state["ml_settings"] = (sample_size, trees, test_size)
    result = st.session_state.get("ml_result")
    if result is None:
        st.info("Atur parameter, lalu pilih **Latih dan evaluasi model** untuk menjalankan eksperimen.")
        return
    st.caption(f"Hasil konfigurasi terakhir: {st.session_state.get('ml_settings')}")
    metrics = [("Accuracy", result["accuracy"]), ("Precision", result["precision"]), ("Recall", result["recall"]), ("F1-score", result["f1"]), ("ROC-AUC", result["roc_auc"])]
    cols = st.columns(5, gap="medium")
    for col, (label, value) in zip(cols, metrics):
        with col:
            st.metric(label, f"{value:.3f}")
    left, right = st.columns([1, 1.25], gap="large")
    with left:
        question("Confusion matrix", "Baris = label aktual; kolom = prediksi model.")
        cm = result["matrix"]
        fig = go.Figure(data=go.Heatmap(z=cm, x=["Prediksi: tidak", "Prediksi: diabetes"], y=["Aktual: tidak", "Aktual: diabetes"], text=cm, texttemplate="%{text}", colorscale=[[0, "#E8E3D9"], [1, "#718579"]], showscale=False))
        fig.update_layout(height=330, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(color=INK), margin=dict(l=8,r=8,t=18,b=8))
        show_plotly(fig)
    with right:
        question("Fitur paling berpengaruh dalam model", "Feature importance menunjukkan kontribusi relatif dalam model, bukan hubungan sebab-akibat.")
        top = result["features"].head(10).sort_values("Importance")
        fig = px.bar(top, x="Importance", y="Fitur", orientation="h", color="Importance", color_continuous_scale=["#D8D2C6", ACCENT])
        style_fig(fig, 330).update_layout(coloraxis_showscale=False, margin=dict(l=8,r=8,t=12,b=8))
        show_plotly(fig)
    report = ["LAPORAN EVALUASI RANDOM FOREST", "Dataset: BRFSS 2015 Diabetes Health Indicators", f"Sampel: {sample_size:,}", f"Pohon: {trees}", f"Data uji: {int(test_size*100)}%", f"Data latih: {result['train_rows']:,}", f"Data uji: {result['test_rows']:,}", "", *[f"{k}: {v:.4f}" for k,v in [("Accuracy",result['accuracy']), ("Precision",result['precision']), ("Recall",result['recall']), ("F1-score",result['f1']), ("ROC-AUC",result['roc_auc'])]], "", "Catatan: hasil untuk pembelajaran, bukan diagnosis medis. Feature importance bukan bukti kausalitas."]
    st.download_button("Unduh hasil evaluasi (.txt)", "\n".join(report), file_name="evaluasi_random_forest.txt", mime="text/plain")


# -----------------------------------------------------------------------------
# Halaman: Laporan ringkas
# -----------------------------------------------------------------------------
def page_laporan() -> None:
    intro(
        "Ringkasan analisis yang siap disimpan",
        "Buat ringkasan otomatis berdasarkan filter aktif. Ringkasan ini mencakup jumlah responden, prevalensi, "
        "rata-rata BMI, dan catatan interpretasi data.",
    )
    stop_if_empty()
    rate = CASES / N * 100
    avg_bmi = filtered["BMI"].mean()
    c1, c2, c3 = st.columns(3, gap="large")
    c1.metric("Responden", fmt_int(N))
    c2.metric("Melaporkan diabetes", fmt_int(CASES))
    c3.metric("Prevalensi", fmt_pct(rate))
    st.markdown("### Ikhtisar")
    st.write(f"Dari **{fmt_int(N)}** responden yang sesuai dengan filter, **{fmt_int(CASES)}** responden ({fmt_pct(rate)}) melaporkan diabetes. Rata-rata BMI pada kelompok terpilih adalah **{fmt_dec(avg_bmi)}**.")
    st.markdown("### Distribusi status")
    status_counts = filtered["Status"].value_counts().reindex(STATUS_ORDER, fill_value=0)
    for label, count in status_counts.items():
        st.write(f"- {label}: {fmt_int(count)} responden")
    report = "\n".join([
        "RINGKASAN ANALISIS DIABETES — BRFSS 2015", "",
        f"Jumlah responden terpilih: {N}", f"Responden melaporkan diabetes: {CASES}",
        f"Prevalensi: {rate:.2f}%", f"Rata-rata BMI: {avg_bmi:.2f}",
        f"Tidak diabetes: {int(status_counts.get('Tidak Diabetes', 0))}",
        f"Diabetes: {int(status_counts.get('Diabetes', 0))}", "",
        "Catatan: data berasal dari survei tahun 2015 dan berdasarkan pengakuan responden. Hubungan antarvariabel tidak membuktikan sebab-akibat. Dashboard ini bukan alat diagnosis medis."
    ])
    st.download_button("Unduh ringkasan (.txt)", report, file_name="ringkasan_analisis_diabetes.txt", mime="text/plain")
    st.download_button("Unduh data terfilter (.csv)", filtered[RAW_COLS].to_csv(index=False).encode("utf-8-sig"), file_name="data_diabetes_terfilter.csv", mime="text/csv")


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
    "Machine Learning": page_machine_learning,
    "Laporan": page_laporan,
    "Kamus data": page_kamus,
}[page]()
