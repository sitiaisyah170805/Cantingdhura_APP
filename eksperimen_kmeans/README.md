# Eksperimen K-Means Segmentasi Pelanggan Cantingdhurâ

> **Catatan Penting:** Seluruh eksperimen pada folder ini menggunakan **dataset simulasi** sebanyak 60 pelanggan (`dataset_pelanggan.csv`), **bukan** data transaksi pelanggan nyata dari database utama Django (`db.sqlite3`).

## 1. Tujuan Eksperimen

Eksperimen ini bertujuan untuk membandingkan beberapa konfigurasi algoritma klasterisasi **K-Means** dan menentukan konfigurasi terbaik berdasarkan metrik **Silhouette Score** guna mendukung fitur **Segmen Pelanggan** pada aplikasi Cantingdhurâ.

## 2. Sumber dan Sifat Dataset

- **Berkas dataset:** `eksperimen_kmeans/dataset_pelanggan.csv`
- **Jumlah data:** 60 pelanggan simulasi (`SIM-001` sampai `SIM-060`).
- **Sifat data:** Data simulasi sintetis yang dibuat secara deterministik (`random_seed = 42`) dan dipisahkan dari database utama Django.
- **Pola perilaku simulasi:**
  - **Sering Bertransaksi (16 pelanggan):** frekuensi tinggi (4–8 transaksi), total nilai menengah–tinggi, dan recency singkat (5–49 hari).
  - **Sesekali Bertransaksi (39 pelanggan):** frekuensi rendah (1–3 transaksi), total nilai lebih kecil, dan recency lebih lama (60–184 hari).
  - **Pembelian Besar (5 pelanggan):** frekuensi sedang (2–4 transaksi) namun total nilai transaksi sangat besar (kisaran jutaan hingga belasan juta rupiah) dan recency bervariasi (40–139 hari).

## 3. Fitur yang Digunakan

1. `Frekuensi`: jumlah transaksi pelanggan.
2. `Total_Nilai`: total nilai transaksi pelanggan (dalam Rupiah).
3. `Recency`: jarak hari sejak transaksi terakhir.

## 4. Metode Pengujian

Seluruh kombinasi pengujian dijalankan secara sistematis melalui `eksperimen_kmeans/eksperimen.py` dengan parameter tetap `random_state=42` dan `n_init=20`:

- **Jumlah klaster (`K`):** 2, 3, 4, dan 5.
- **Standardisasi fitur:**
  - Tanpa standardisasi (skala asli).
  - Dengan `StandardScaler` (mean = 0, standar deviasi = 1).
- **Kombinasi fitur:**
  - `Frekuensi, Total_Nilai, Recency` (3 fitur).
  - `Frekuensi, Recency` (2 fitur tanpa `Total_Nilai`).

Total terdapat **16 konfigurasi** (`4 × 2 × 2`), dan seluruhnya dievaluasi terlebih dahulu menggunakan `silhouette_score` dari `scikit-learn` sebelum memilih konfigurasi terbaik.

Cara menjalankan ulang eksperimen dari root proyek:

```powershell
.\venv\Scripts\python.exe eksperimen_kmeans\eksperimen.py
```

## 5. Hasil Perbandingan (16 Konfigurasi)

| Nama Konfigurasi | K | Standardisasi | Fitur | Silhouette Score | Keterangan |
|---|---:|---|---|---:|---|
| K=2 \| Tanpa Standardisasi \| Frekuensi, Total_Nilai, Recency | 2 | Tanpa Standardisasi | Frekuensi, Total_Nilai, Recency | **0.8742** | Tertinggi secara numerik murni |
| K=3 \| Tanpa Standardisasi \| Frekuensi, Total_Nilai, Recency | 3 | Tanpa Standardisasi | Frekuensi, Total_Nilai, Recency | 0.7457 | - |
| K=4 \| Tanpa Standardisasi \| Frekuensi, Total_Nilai, Recency | 4 | Tanpa Standardisasi | Frekuensi, Total_Nilai, Recency | 0.7587 | - |
| K=5 \| Tanpa Standardisasi \| Frekuensi, Total_Nilai, Recency | 5 | Tanpa Standardisasi | Frekuensi, Total_Nilai, Recency | 0.7633 | - |
| K=2 \| StandardScaler \| Frekuensi, Total_Nilai, Recency | 2 | StandardScaler | Frekuensi, Total_Nilai, Recency | 0.5765 | - |
| **K=3 \| StandardScaler \| Frekuensi, Total_Nilai, Recency** | **3** | **StandardScaler** | **Frekuensi, Total_Nilai, Recency** | **0.6551** | **Tertinggi dengan StandardScaler** |
| K=4 \| StandardScaler \| Frekuensi, Total_Nilai, Recency | 4 | StandardScaler | Frekuensi, Total_Nilai, Recency | 0.5048 | - |
| K=5 \| StandardScaler \| Frekuensi, Total_Nilai, Recency | 5 | StandardScaler | Frekuensi, Total_Nilai, Recency | 0.4833 | - |
| K=2 \| Tanpa Standardisasi \| Frekuensi, Recency | 2 | Tanpa Standardisasi | Frekuensi, Recency | 0.6027 | - |
| K=3 \| Tanpa Standardisasi \| Frekuensi, Recency | 3 | Tanpa Standardisasi | Frekuensi, Recency | 0.5721 | - |
| K=4 \| Tanpa Standardisasi \| Frekuensi, Recency | 4 | Tanpa Standardisasi | Frekuensi, Recency | 0.5869 | - |
| K=5 \| Tanpa Standardisasi \| Frekuensi, Recency | 5 | Tanpa Standardisasi | Frekuensi, Recency | 0.5689 | - |
| K=2 \| StandardScaler \| Frekuensi, Recency | 2 | StandardScaler | Frekuensi, Recency | 0.6532 | - |
| K=3 \| StandardScaler \| Frekuensi, Recency | 3 | StandardScaler | Frekuensi, Recency | 0.4997 | - |
| K=4 \| StandardScaler \| Frekuensi, Recency | 4 | StandardScaler | Frekuensi, Recency | 0.4784 | - |
| K=5 \| StandardScaler \| Frekuensi, Recency | 5 | StandardScaler | Frekuensi, Recency | 0.4488 | - |

## 6. Konfigurasi Terbaik dan Alasannya

1. **Pemenang Silhouette Score tertinggi secara numerik murni:**
   - **Konfigurasi:** `K=2 | Tanpa Standardisasi | Frekuensi, Total_Nilai, Recency`
   - **Silhouette Score:** `0.8742` (melampaui target `0.5`).
   - **Analisis kritis:** Nilai ini tinggi karena `Total_Nilai` berada pada skala jutaan hingga belasan juta rupiah, sedangkan `Frekuensi` (1–8) dan `Recency` (5–184) berskala jauh lebih kecil. Tanpa standardisasi, jarak Euclidean didominasi hampir sepenuhnya oleh `Total_Nilai`, sehingga model hanya memisahkan 5 pelanggan bernilai pembelian besar (rata-rata `Rp10.654.200`) dari 55 pelanggan lainnya (yang menggabungkan pembeli sering dan pembeli sesekali ke dalam satu klaster dengan rata-rata recency `94,85` hari).

2. **Konfigurasi terbaik dengan standardisasi (`StandardScaler`) dan paling layak untuk 3 segmen bisnis:**
   - **Konfigurasi:** `K=3 | StandardScaler | Frekuensi, Total_Nilai, Recency`
   - **Silhouette Score:** `0.6551` (juga melampaui target `0.5`).
   - **Alasan:** `StandardScaler` menyetarakan kontribusi `Frekuensi`, `Total_Nilai`, dan `Recency`, sehingga K-Means berhasil memisahkan tiga segmen pelanggan yang bermakna:
     - **Klaster 0 (5 pelanggan):** rata-rata frekuensi `2,60`, rata-rata transaksi `Rp10.654.200`, recency `94,60` hari (*Pembeli Partai Besar*).
     - **Klaster 1 (16 pelanggan):** rata-rata frekuensi `6,25`, rata-rata transaksi `Rp2.148.250`, recency `28,56` hari (*Pembeli Setia*).
     - **Klaster 2 (39 pelanggan):** rata-rata frekuensi `1,77`, rata-rata transaksi `Rp467.897`, recency `122,05` hari (*Pembeli Sesekali*).

3. **Pengaruh penghapusan `Total_Nilai`:**
   - Ketika `Total_Nilai` dihapus (hanya `Frekuensi, Recency`), pelanggan partai besar tidak lagi terdeteksi sebagai klaster tersendiri dan nilai Silhouette untuk `K=3` turun (`0.5721` tanpa scaling; `0.4997` dengan `StandardScaler`). Artinya, `Total_Nilai` penting dipertahankan bersama `StandardScaler`.

## 7. Evaluasi Integrasi dengan `core/data/segmen_kmeans.json`

Pada tahap ini, `core/data/segmen_kmeans.json` **belum ditimpa secara otomatis** karena:
1. Konfigurasi dengan Silhouette tertinggi absolut (`K=2` tanpa standardisasi, `0.8742`) hanya menghasilkan 2 klaster dan bias terhadap skala `Total_Nilai`, sehingga tidak cocok untuk halaman Segmen Pelanggan yang menampilkan 3 segmen strategi.
2. Seluruh dataset pada `eksperimen_kmeans/dataset_pelanggan.csv` masih berupa **data simulasi** (60 baris), sementara database utama baru memiliki data transaksi nyata yang sangat terbatas.
3. `core/data/segmen_kmeans.json` saat ini menjadi baseline teruji pada aplikasi Django dan `SegmenPelangganTests`. Apabila disetujui, kandidat paling tepat untuk pembaruan simulasi `K=3` adalah hasil `K=3 | StandardScaler | Frekuensi, Total_Nilai, Recency` (`Silhouette = 0,66` / `0,6551`).

## 8. Keterbatasan Penggunaan Data Simulasi

- Pola distribusi (jumlah anggota tiap kelompok, rentang frekuensi, nilai transaksi, dan recency) dibentuk dari asumsi simulasi, bukan observasi historis pelanggan nyata Cantingdhurâ.
- Nilai Silhouette yang baik pada dataset simulasi (`0.6551` dengan `StandardScaler` atau `0.8742` tanpa standardisasi) tidak otomatis menjamin skor yang sama ketika model dijalankan pada data transaksi riil di masa mendatang.
- Model perlu dievaluasi ulang ketika transaksi pelanggan nyata pada model `Pesanan` sudah cukup banyak dan beragam.
