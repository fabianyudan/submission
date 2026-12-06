# Proyek Analisis Data: Bike Sharing Dataset 🚲

Analisis data penyewaan sepeda Capital Bikeshare (Washington D.C., 2011–2012) beserta dashboard interaktif Streamlit.

## Pertanyaan Bisnis
1. Berapa rata-rata penyewaan sepeda harian (`cnt`) pada setiap kondisi cuaca dan musim sepanjang 2011–2012, dan berapa persen penurunannya saat hujan/salju ringan dibanding cuaca cerah?
2. Pada jam berapa puncak rata-rata penyewaan terjadi di hari kerja vs akhir pekan/libur selama 2012, dan berapa kontribusi pengguna *registered* vs *casual* pada jam puncak tersebut?

## Struktur Direktori
```
submission
├── dashboard
│   ├── dashboard.py
│   ├── main_data.csv          # data harian bersih (hasil notebook)
│   └── main_data_hour.csv     # data per jam bersih (hasil notebook)
├── data
│   ├── day.csv
│   ├── hour.csv
│   └── Readme.txt
├── notebook.ipynb
├── README.md
├── requirements.txt
└── url.txt
```

## Setup Environment
Gunakan Python 3.9 atau lebih baru.

```
python -m venv venv
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
```

## Menjalankan Dashboard
Jalankan dari folder utama proyek:

```
streamlit run dashboard/dashboard.py
```

Dashboard akan terbuka di browser (biasanya `http://localhost:8501`).

## Menjalankan Notebook
Buka `notebook.ipynb` dari folder utama proyek (path data memakai `data/day.csv` dan `data/hour.csv`), lalu pilih *Run All*.
Notebook menghasilkan ulang `dashboard/main_data.csv` dan `dashboard/main_data_hour.csv`.

## Sumber Data
Fanaee-T, Hadi, and Gama, Joao, "Event labeling combining ensemble detectors and background knowledge", Progress in Artificial Intelligence (2013): pp. 1-15, Springer Berlin Heidelberg, doi:10.1007/s13748-013-0040-3.
