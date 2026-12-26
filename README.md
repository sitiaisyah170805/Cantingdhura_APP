# Cantingdhurâ

Aplikasi katalog batik Madura dan pemesanan produk secara daring. Aplikasi ini
dibuat menggunakan Python, Django, dan SQLite.

## Menjalankan aplikasi

Pastikan Python sudah terpasang, lalu jalankan perintah berikut dari folder
proyek.

1. Buat virtual environment:

   ```powershell
   python -m venv venv
   ```

2. Aktifkan virtual environment di Windows PowerShell:

   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

   Jika menggunakan Command Prompt, jalankan `venv\Scripts\activate.bat`.

3. Pasang dependensi, siapkan database, isi data awal, lalu jalankan server:

   ```powershell
   pip install -r requirements.txt
   python manage.py migrate
   python manage.py seed_produk
   python manage.py runserver
   ```

4. Buka halaman utama di http://127.0.0.1:8000/ atau halaman admin di
   http://127.0.0.1:8000/admin/.

Buat akun admin dengan perintah berikut, lalu ikuti petunjuk di terminal:

```powershell
python manage.py createsuperuser
```

Pengelola yang masuk dengan akun staf dapat membuka dashboard simulasi di
http://127.0.0.1:8000/dashboard/. Dashboard merangkum pesanan yang tersimpan
tanpa mengubah struktur data.

`db.sqlite3` tidak disertakan di GitHub. Karena itu, setiap kali menyiapkan
proyek dari awal, jalankan `migrate` dan `seed_produk` untuk membuat database
dan mengisi data simulasi (aman dijalankan berulang kali tanpa menggandakan data).

## Data simulasi dan foto produk

- Perintah `python manage.py seed_produk` mengisi 8 produk batik simulasi beserta
  10 pesanan simulasi dengan status bervariasi (`Menunggu DP`, `DP Diterima`,
  `Diproses`, `Selesai`, dan `Dibatalkan`).
- Nomor WhatsApp simulasi `081200000001` sampai `081200000010` dapat dipakai
  untuk mencoba halaman **Pesananku** (`/pesananku/`).
- Gambar banner dan motif batik saat ini menggunakan placeholder di
  `core/static/core/image/`. Ganti berkas gambar di folder tersebut (atau perbarui
  kolom `gambar` produk) dengan foto milik kelompok bila sudah tersedia.

## Menjalankan tes

```powershell
python manage.py test
```