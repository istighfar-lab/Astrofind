# AstroFind — Pencarian Planet Ekstrasurya dengan Binary Search, Jump Search, dan Sequential Search

AstroFind adalah aplikasi web edukatif untuk mencari data planet dari dataset **NASA Exoplanet Archive – Planetary Systems**. Aplikasi menggunakan `pl_name` sebagai kunci pencarian dan membandingkan Binary Search iteratif, Jump Search, dan Sequential Search pada katalog terfilter yang sama.

Proyek ini menerapkan paradigma Divide and Conquer, menunjukkan syarat bahwa data Binary Search dan Jump Search harus terurut, serta membandingkan perilaku pencarian logaritmik, lompatan blok, dan linear.

## Tujuan proyek

- Mengimplementasikan Binary Search, Jump Search, dan Sequential Search untuk mencari nama planet ekstrasurya.
- Membandingkan jumlah perbandingan dan waktu pencarian murni pada data yang sama.
- Memvisualisasikan langkah Binary Search (indeks kiri, tengah, dan kanan) serta jejak langkah Jump Search (iterasi dan indeks diperiksa).
- Menampilkan atribut planet yang tersedia setelah pencarian berhasil.
- Menguji algoritma pencarian pada beberapa ukuran dataset dan skenario kueri yang dapat diulang.

## Fitur aplikasi

- Mencari planet berdasarkan nama (`pl_name`), dengan mengabaikan spasi di awal/akhir dan perbedaan huruf besar-kecil.
- Memfilter katalog berdasarkan rentang periode orbit (`pl_orbper`) dan massa planet (`pl_bmasse`).
- Menampilkan jumlah seluruh planet dan jumlah planet yang lolos filter aktif.
- Menampilkan detail planet: bintang induk, metode dan tahun penemuan, periode orbit, sumbu semi-mayor, radius, dan massa. Nilai kosong ditampilkan sebagai **Tidak tersedia**, bukan diganti nol.
- Membandingkan jumlah perbandingan dan waktu pencarian Binary Search, Jump Search, dan Sequential Search.
- Menampilkan jejak Binary Search dan Jump Search beserta grafik Matplotlib pada setiap iterasi.
- Menjelajahi katalog hasil filter dalam tabel yang dapat dibuka.

## Algoritma dan pengukuran

Ketiga algoritma menerima daftar nama planet ternormalisasi yang sama setelah filter diterapkan. Data diurutkan secara leksikografis menaik sebelum pencarian. Pengukuran waktu memakai `time.perf_counter()` dan tidak memasukkan waktu pemuatan CSV, preprocessing, penyiapan filter, maupun sorting.

| Algoritma | Kasus terbaik | Kasus rata-rata | Kasus terburuk | Ruang tambahan |
|---|---:|---:|---:|---:|
| Sequential Search | `O(1)` | `O(n)` | `O(n)` | `O(1)` |
| Jump Search | `O(1)` | `O(√n)` | `O(√n)` | `O(1)` |
| Binary Search iteratif | `O(1)` | `O(log n)` | `O(log n)` | `O(1)` |

Saat pencatatan jejak diaktifkan, riwayat Binary Search menggunakan ruang tambahan hingga `O(log n)` dan Jump Search hingga `O(√n)`.

## Dataset dan preprocessing

**Sumber:** NASA Exoplanet Archive, *Planetary Systems*  
**Arsip:** <https://exoplanetarchive.ipac.caltech.edu/>

Simpan CSV di `data/planets.csv`. Modul preprocessing melakukan langkah berikut:

1. Memilih baris `default_flag = 1` jika kolom tersebut tersedia.
2. Mempertahankan kolom `pl_name`, `hostname`, `discoverymethod`, `disc_year`, `pl_orbper`, `pl_orbsmax`, `pl_rade`, dan `pl_bmasse`.
3. Membuang baris tanpa nama planet yang dapat digunakan dan membuat kunci pencarian ternormalisasi, sambil mempertahankan nama asli untuk ditampilkan.
4. Memvalidasi kolom numerik dan mempertahankan nilai pengukuran yang kosong sebagai nilai kosong.
5. Memastikan kunci nama planet unik dan mengurutkan data berdasarkan kunci tersebut.

## Struktur repository

```text
AstroFind/
├── app.py                  # Antarmuka Streamlit dan alur pencarian interaktif
├── data_preprocessing.py   # Pemuatan, validasi, pembersihan, dan pengurutan CSV
├── search_algorithms.py    # Binary Search, Jump Search, Sequential Search, dan jejak langkah
├── requirements.txt        # Dependensi Python untuk penggunaan dan deployment
├── README.md
├── milkyway.jpg            # Gambar latar antarmuka
└── data/
    └── planets.csv         # Snapshot dataset NASA yang diperlukan aplikasi (tambahkan manual)
```

## Menjalankan secara lokal

Persyaratan: Python versi 3.10 atau lebih baru.

Buat virtual environment:

```bash
python -m venv .venv
```

Aktifkan environment:

```bash
# Linux/macOS, bash atau zsh
source .venv/bin/activate

# Linux, fish
source .venv/bin/activate.fish

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Pasang dependensi dan jalankan aplikasi dari folder utama proyek:

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

Pastikan dataset berada di `data/planets.csv` dan gambar latar di `milkyway.jpg`.
