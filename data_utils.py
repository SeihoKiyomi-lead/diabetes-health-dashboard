from pathlib import Path
import pandas as pd
import streamlit as st
from config import AGE_LABELS, EDU_LABELS, INCOME_LABELS, GENHLTH_LABELS, SEX_LABELS, BMI_BINS, BMI_LABELS, STATUS_ORDER

def fmt_int(n) -> str:
    return f"{int(n):,}".replace(",", ".")


def fmt_dec(x, digits: int = 1) -> str:
    return f"{x:.{digits}f}".replace(".", ",")


def fmt_pct(x, digits: int = 1) -> str:
    return fmt_dec(x, digits) + "%"


@st.cache_data(show_spinner="Memuat dataset BRFSS 2015…")
def load_data(data_path: Path) -> pd.DataFrame:
    data = pd.read_csv(data_path)
    missing = {"Diabetes_binary", "BMI", "Age", "Sex"}.difference(data.columns)
    if missing:
        raise ValueError("Kolom penting tidak ada: " + ", ".join(sorted(missing)))
    raw_cols = list(data.columns)
    data = data.astype("int16")
    out = data.copy()
    out["Status"] = pd.Categorical(
        data["Diabetes_binary"].map({0: "Tidak Diabetes", 1: "Diabetes"}), categories=STATUS_ORDER
    )
    out["Usia"] = pd.Categorical(data["Age"].map(AGE_LABELS), categories=list(AGE_LABELS.values()), ordered=True)
    out["Jenis kelamin"] = pd.Categorical(data["Sex"].map(SEX_LABELS), categories=list(SEX_LABELS.values()))
    out["Kategori BMI"] = pd.cut(data["BMI"], bins=BMI_BINS, labels=BMI_LABELS, right=False)
    out["Pendidikan"] = pd.Categorical(
        data["Education"].map(EDU_LABELS), categories=list(EDU_LABELS.values()), ordered=True
    )
    out["Penghasilan"] = pd.Categorical(
        data["Income"].map(INCOME_LABELS), categories=list(INCOME_LABELS.values()), ordered=True
    )
    out["Kesehatan umum"] = pd.Categorical(
        data["GenHlth"].map(GENHLTH_LABELS), categories=list(GENHLTH_LABELS.values()), ordered=True
    )
    out.attrs["raw_cols"] = raw_cols
    return out


def apply_filters(data, age_lo, age_hi, sex_codes, bmi_lo, bmi_hi):
    mask = (
        data["Age"].between(age_lo, age_hi)
        & data["BMI"].between(bmi_lo, bmi_hi)
        & data["Sex"].isin(sex_codes)
    )
    return data[mask]
