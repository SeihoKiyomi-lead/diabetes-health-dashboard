DIABETES HEALTH INDICATORS — V3 REDESIGN

Struktur proyek:
- app.py: alur utama, sidebar, filter, dan pemanggilan halaman.
- config.py: warna, label kategori, dan kamus data.
- data_utils.py: pembacaan dataset, pemformatan angka, dan filter data.
- charts.py: fungsi analisis dan konfigurasi grafik yang dipakai bersama.
- diabetes_binary_health_indicators_BRFSS2015.csv: dataset.
- .streamlit/config.toml: tema dark Streamlit.

Menjalankan aplikasi:
1. Ekstrak seluruh isi ZIP ke satu folder.
2. Buka terminal pada folder yang berisi app.py.
3. Jalankan: python -m pip install -r requirements.txt
4. Jalankan: python -m streamlit run app.py

Catatan:
- Dataset harus tetap berada satu folder dengan app.py.
- Aplikasi ini untuk pembelajaran dan eksplorasi data, bukan alat diagnosis.
- Data dan alur analisis dari V3 dipertahankan; perubahan utama adalah desain visual dan pemisahan kode pendukung.
