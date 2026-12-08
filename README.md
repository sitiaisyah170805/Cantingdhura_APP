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
dan mengisi data awal.

## Menjalankan tes

```powershell
python manage.py test
```