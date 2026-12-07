DIABETES HEALTH DASHBOARD — V5 PEARL GLASS REFINEMENT

Basis:
- Dibangun dari struktur proyek DiabetesStreamlitV3.
- Dataset BRFSS 2015 dan halaman analisis utama dipertahankan.

Arah desain:
- Palet Pearl / Arctic Sage: putih mutiara, slate kebiruan, dan aksen teal-sage dengan panel translucent bergaya liquid glass.
- Tipografi editorial, ruang atas halaman lebih lega, sudut membulat, refleksi kaca, dan bayangan berlapis.
- Animasi masuk halaman, stagger ringan pada elemen, hover tombol, dan scroll reveal berbasis CSS view-timeline pada browser yang mendukung.
- Kontras gridline, label sumbu, dan area plot ditingkatkan agar indikator lebih mudah dibaca. Grafik Plotly tetap mendukung hover dan tooltip.

Halaman:
1. Ringkasan
2. Faktor risiko
3. Eksplorasi data
4. Visualisasi
5. Machine Learning (Random Forest)
6. Laporan
7. Kamus data

Menjalankan secara lokal (PowerShell):
1. Ekstrak ZIP.
2. Buka PowerShell pada folder yang berisi app.py.
3. Jalankan:
   python -m pip install -r requirements.txt
   python -m streamlit run app.py

Catatan:
- Python 3.10+ direkomendasikan. Jika instalasi scikit-learn bermasalah pada versi Python yang sangat baru, gunakan Python 3.12 atau 3.13.
- Animasi scroll reveal bergantung pada dukungan CSS view-timeline browser. Pada browser yang belum mendukung, animasi masuk halaman dan hover tetap tersedia.
- Streamlit merender ulang halaman saat interaksi; transisi halaman bukan animasi SPA penuh seperti website React.
- Model Random Forest adalah eksperimen edukatif, bukan alat diagnosis medis. Feature importance tidak membuktikan sebab-akibat.
- Sebelum mengganti repository yang sudah online, jalankan dan periksa aplikasi ini secara lokal terlebih dahulu.
- Tombol primary dan download diberi aturan warna teks eksplisit agar label tidak hilang pada variasi versi Streamlit.
- Efek semi-liquid-glass diterapkan pada hero, sidebar, kartu metrik, kontainer, dan panel grafik; blur/reflective styling dapat tampak berbeda tergantung browser dan perangkat.

- Area konten diberi padding atas tambahan untuk mengurangi kesan hero/header terpotong di viewport.
