from pathlib import Path

DATA_PATH = Path(__file__).parent / "diabetes_binary_health_indicators_BRFSS2015.csv"

# Palet Pearl / Arctic Sage: nuansa dingin, bersih, dan kontras untuk data.
INK, MUTED = "#263746", "#647586"
RULE, GRID, PAPER = "#B9C8D5", "#D2DDE6", "#EAF0F5"
SURFACE, SURFACE_ALT = "#F7FAFC", "#EAF1F6"
ACCENT, BASE = "#4F817B", "#9AAEBC"
COLORS = {"Tidak Diabetes": BASE, "Diabetes": ACCENT}
STATUS_ORDER = ["Tidak Diabetes", "Diabetes"]
FONT_STACK = "Inter, Segoe UI, Helvetica, Arial, sans-serif"
MIN_N = 30

# Kamus data: arti kolom dan label kode. Diadaptasi dari dokumentasi BRFSS 2015.
# -----------------------------------------------------------------------------
AGE_LABELS = {
    1: "18–24", 2: "25–29", 3: "30–34", 4: "35–39", 5: "40–44", 6: "45–49", 7: "50–54",
    8: "55–59", 9: "60–64", 10: "65–69", 11: "70–74", 12: "75–79", 13: "≥ 80",
}
EDU_LABELS = {
    1: "Tidak sekolah / TK", 2: "Kelas 1–8", 3: "Kelas 9–11", 4: "Lulus SMA / GED",
    5: "Kuliah 1–3 tahun", 6: "Sarjana (≥ 4 tahun)",
}
INCOME_LABELS = {
    1: "< $10 rb", 2: "$10–15 rb", 3: "$15–20 rb", 4: "$20–25 rb",
    5: "$25–35 rb", 6: "$35–50 rb", 7: "$50–75 rb", 8: "≥ $75 rb",
}
GENHLTH_LABELS = {1: "Sangat baik", 2: "Baik", 3: "Cukup", 4: "Kurang baik", 5: "Buruk"}
SEX_LABELS = {0: "Perempuan", 1: "Laki-laki"}
BMI_BINS = [0, 18.5, 25, 30, 1000]
BMI_LABELS = ["Kurus (< 18,5)", "Normal (18,5–24,9)", "Kelebihan berat (25–29,9)", "Obesitas (≥ 30)"]

# Kondisi ya/tidak yang dibandingkan di halaman Faktor risiko
BINARY_LABELS = {
    "HighBP": "Tekanan darah tinggi",
    "HighChol": "Kolesterol tinggi",
    "HeartDiseaseorAttack": "Penyakit jantung atau serangan jantung",
    "Stroke": "Pernah stroke",
    "DiffWalk": "Sulit berjalan atau naik tangga",
    "Smoker": "Pernah merokok ≥ 100 batang",
    "PhysActivity": "Aktif secara fisik (30 hari terakhir)",
    "Fruits": "Makan buah ≥ 1 kali sehari",
    "Veggies": "Makan sayur ≥ 1 kali sehari",
    "HvyAlcoholConsump": "Peminum alkohol berat",
    "CholCheck": "Cek kolesterol dalam 5 tahun terakhir",
    "AnyHealthcare": "Punya jaminan layanan kesehatan",
    "NoDocbcCost": "Batal ke dokter karena biaya (12 bulan)",
}

DICTIONARY = [
    ("Diabetes_binary", "Status diabetes menurut pengakuan responden (variabel target)", "0 = tidak, 1 = ya"),
    ("HighBP", "Pernah diberi tahu tenaga kesehatan bahwa tekanan darah tinggi", "0 = tidak, 1 = ya"),
    ("HighChol", "Pernah diberi tahu bahwa kolesterol tinggi", "0 = tidak, 1 = ya"),
    ("CholCheck", "Mengecek kolesterol dalam 5 tahun terakhir", "0 = tidak, 1 = ya"),
    ("BMI", "Indeks massa tubuh (kg/m²)", "Angka; 12 sampai 98"),
    ("Smoker", "Pernah merokok setidaknya 100 batang seumur hidup", "0 = tidak, 1 = ya"),
    ("Stroke", "Pernah didiagnosis stroke", "0 = tidak, 1 = ya"),
    ("HeartDiseaseorAttack", "Pernah didiagnosis penyakit jantung koroner atau serangan jantung", "0 = tidak, 1 = ya"),
    ("PhysActivity", "Melakukan aktivitas fisik di luar pekerjaan dalam 30 hari terakhir", "0 = tidak, 1 = ya"),
    ("Fruits", "Makan buah setidaknya sekali sehari", "0 = tidak, 1 = ya"),
    ("Veggies", "Makan sayur setidaknya sekali sehari", "0 = tidak, 1 = ya"),
    ("HvyAlcoholConsump", "Peminum alkohol berat (laki-laki > 14, perempuan > 7 gelas per minggu)", "0 = tidak, 1 = ya"),
    ("AnyHealthcare", "Memiliki jaminan atau akses layanan kesehatan", "0 = tidak, 1 = ya"),
    ("NoDocbcCost", "Batal ke dokter dalam 12 bulan terakhir karena biaya", "0 = tidak, 1 = ya"),
    ("GenHlth", "Penilaian responden atas kesehatannya secara umum", "1 = sangat baik sampai 5 = buruk"),
    ("MentHlth", "Jumlah hari dalam 30 hari terakhir dengan kesehatan mental tidak baik", "0 sampai 30 hari"),
    ("PhysHlth", "Jumlah hari dalam 30 hari terakhir dengan kesehatan fisik tidak baik", "0 sampai 30 hari"),
    ("DiffWalk", "Sulit berjalan atau menaiki tangga", "0 = tidak, 1 = ya"),
    ("Sex", "Jenis kelamin", "0 = perempuan, 1 = laki-laki"),
    ("Age", "Kelompok usia dalam rentang 5 tahun", "1 = 18–24 sampai 13 = ≥ 80"),
    ("Education", "Jenjang pendidikan tertinggi", "1 = tidak sekolah sampai 6 = sarjana"),
    ("Income", "Penghasilan rumah tangga per tahun (USD)", "1 = < $10 rb sampai 8 = ≥ $75 rb"),
]


# -----------------------------------------------------------------------------
