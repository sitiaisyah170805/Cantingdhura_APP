from django.core.management.base import BaseCommand

from core.models import Pesanan, Produk


PRODUK = (
    {
        'nama': 'Laut Senja',
        'jenis': 'Batik Tulis',
        'motif': 'Laut Senja',
        'harga': '295000.00',
        'gambar': 'core/image/motif-laut-senja.svg',
        'deskripsi': (
            'Batik tulis motif Laut Senja berbahan katun primisima dengan '
            'paduan warna sogan hangat dan biru laut senja. (Data simulasi)'
        ),
        'minimal_dp': 50,
    },
    {
        'nama': 'Kembang Pesisir',
        'jenis': 'Batik Cap',
        'motif': 'Kembang Pesisir',
        'harga': '125000.00',
        'gambar': 'core/image/motif-kembang-pesisir.svg',
        'deskripsi': (
            'Batik cap motif Kembang Pesisir dengan corak bunga khas pesisir '
            'Madura berbahan katun halus yang nyaman dipakai harian. (Data simulasi)'
        ),
        'minimal_dp': 50,
    },
    {
        'nama': 'Ranting Sagara',
        'jenis': 'Batik Tulis',
        'motif': 'Ranting Sagara',
        'harga': '320000.00',
        'gambar': 'core/image/motif-ranting-sagara.svg',
        'deskripsi': (
            'Batik tulis motif Ranting Sagara dengan goresan canting halus '
            'berbentuk sulur ranting dan dedaunan pantai Madura. (Data simulasi)'
        ),
        'minimal_dp': 50,
    },
    {
        'nama': 'Pucuk Madura',
        'jenis': 'Batik Cap',
        'motif': 'Pucuk Madura',
        'harga': '110000.00',
        'gambar': 'core/image/motif-pucuk-madura.svg',
        'deskripsi': (
            'Batik cap motif Pucuk Madura bernuansa biru tua dengan ornamen '
            'tumpal geometris yang rapi untuk busana formal maupun santai. (Data simulasi)'
        ),
        'minimal_dp': 50,
    },
    {
        'nama': 'Bunga Karapan',
        'jenis': 'Batik Tulis',
        'motif': 'Bunga Karapan',
        'harga': '270000.00',
        'gambar': 'core/image/motif-bunga-karapan.svg',
        'deskripsi': (
            'Batik tulis motif Bunga Karapan dengan warna merah marun berani '
            'dan aksen emas lembut khas pengrajin Klampar. (Data simulasi)'
        ),
        'minimal_dp': 50,
    },
    {
        'nama': 'Gelombang Pagi',
        'jenis': 'Batik Cap',
        'motif': 'Gelombang Pagi',
        'harga': '135000.00',
        'gambar': 'core/image/motif-gelombang-pagi.svg',
        'deskripsi': (
            'Batik cap motif Gelombang Pagi dengan pola ombak berulang '
            'berwarna hijau toska teduh dan sentuhan krem keemasan. (Data simulasi)'
        ),
        'minimal_dp': 50,
    },
    {
        'nama': 'Sekar Melati',
        'jenis': 'Batik Tulis',
        'motif': 'Sekar Melati',
        'harga': '345000.00',
        'gambar': 'core/image/motif-sekar-melati.svg',
        'deskripsi': (
            'Batik tulis motif Sekar Melati berbahan katun primisima halus '
            'dengan taburan bunga melati dan warna hijau daun klasik. (Data simulasi)'
        ),
        'minimal_dp': 50,
    },
    {
        'nama': 'Tanjung Bumi',
        'jenis': 'Batik Cap',
        'motif': 'Tanjung Bumi',
        'harga': '145000.00',
        'gambar': 'core/image/motif-tanjung-bumi.svg',
        'deskripsi': (
            'Batik cap motif Tanjung Bumi dengan pola belah ketupat sogan '
            'klasik yang cocok untuk kemeja maupun kain panjang. (Data simulasi)'
        ),
        'minimal_dp': 50,
    },
)

PESANAN_CONTOH = (
    {
        'nama_pemesan': 'Rina Contoh',
        'nomor_whatsapp': '081200000001',
        'produk': 'Laut Senja',
        'jenis': 'biasa',
        'alamat': 'Jl. Simulasi Melati No. 1, Pamekasan (Data Simulasi)',
        'jumlah': 1,
        'catatan': 'Kemasan rapi untuk hadiah (data simulasi).',
        'deskripsi_custom': '',
        'status': 'Menunggu DP',
    },
    {
        'nama_pemesan': 'Budi Contoh',
        'nomor_whatsapp': '081200000002',
        'produk': 'Kembang Pesisir',
        'jenis': 'biasa',
        'alamat': 'Jl. Simulasi Pesisir No. 2, Pamekasan (Data Simulasi)',
        'jumlah': 2,
        'catatan': 'Kirim saat jam kerja (data simulasi).',
        'deskripsi_custom': '',
        'status': 'DP Diterima',
    },
    {
        'nama_pemesan': 'Sari Contoh',
        'nomor_whatsapp': '081200000003',
        'produk': 'Ranting Sagara',
        'jenis': 'custom',
        'alamat': 'Jl. Simulasi Kenanga No. 3, Sumenep (Data Simulasi)',
        'jumlah': 1,
        'catatan': 'Mohon konfirmasi warna sebelum pewarnaan.',
        'deskripsi_custom': 'Kain katun primisima 2,2 meter warna dasar coklat sogan.',
        'status': 'Diproses',
    },
    {
        'nama_pemesan': 'Doni Contoh',
        'nomor_whatsapp': '081200000004',
        'produk': 'Bunga Karapan',
        'jenis': 'biasa',
        'alamat': 'Jl. Simulasi Mawar No. 4, Bangkalan (Data Simulasi)',
        'jumlah': 1,
        'catatan': 'Sudah diterima dengan baik (data simulasi).',
        'deskripsi_custom': '',
        'status': 'Selesai',
    },
    {
        'nama_pemesan': 'Ayu Simulasi',
        'nomor_whatsapp': '081200000005',
        'produk': 'Pucuk Madura',
        'jenis': 'biasa',
        'alamat': 'Jl. Simulasi Anggrek No. 5, Sampang (Data Simulasi)',
        'jumlah': 3,
        'catatan': 'Untuk seragam keluarga (data simulasi).',
        'deskripsi_custom': '',
        'status': 'Menunggu DP',
    },
    {
        'nama_pemesan': 'Fajar Simulasi',
        'nomor_whatsapp': '081200000006',
        'produk': 'Gelombang Pagi',
        'jenis': 'custom',
        'alamat': 'Jl. Simulasi Cempaka No. 6, Surabaya (Data Simulasi)',
        'jumlah': 2,
        'catatan': 'Ukuran kain dibuat seragam.',
        'deskripsi_custom': 'Motif gelombang diperkecil dengan aksen biru muda.',
        'status': 'DP Diterima',
    },
    {
        'nama_pemesan': 'Nadia Simulasi',
        'nomor_whatsapp': '081200000007',
        'produk': 'Sekar Melati',
        'jenis': 'custom',
        'alamat': 'Jl. Simulasi Flamboyan No. 7, Sidoarjo (Data Simulasi)',
        'jumlah': 1,
        'catatan': 'Pengerjaan standar tanpa terburu-buru.',
        'deskripsi_custom': 'Tambahan pinggiran motif melati kecil warna emas.',
        'status': 'Diproses',
    },
    {
        'nama_pemesan': 'Hendra Simulasi',
        'nomor_whatsapp': '081200000008',
        'produk': 'Tanjung Bumi',
        'jenis': 'biasa',
        'alamat': 'Jl. Simulasi Teratai No. 8, Malang (Data Simulasi)',
        'jumlah': 2,
        'catatan': '',
        'deskripsi_custom': '',
        'status': 'Selesai',
    },
    {
        'nama_pemesan': 'Laras Simulasi',
        'nomor_whatsapp': '081200000009',
        'produk': 'Laut Senja',
        'jenis': 'biasa',
        'alamat': 'Jl. Simulasi Dahlia No. 9, Gresik (Data Simulasi)',
        'jumlah': 1,
        'catatan': 'Dibatalkan karena ganti pilihan motif (data simulasi).',
        'deskripsi_custom': '',
        'status': 'Dibatalkan',
    },
    {
        'nama_pemesan': 'Bagus Simulasi',
        'nomor_whatsapp': '081200000010',
        'produk': 'Sekar Melati',
        'jenis': 'custom',
        'alamat': 'Jl. Simulasi Kamboja No. 10, Pamekasan (Data Simulasi)',
        'jumlah': 2,
        'catatan': 'Dibatalkan atas permintaan pemesan (data simulasi).',
        'deskripsi_custom': 'Permintaan motif khusus warna indigo.',
        'status': 'Dibatalkan',
    },
)


class Command(BaseCommand):
    help = 'Mengisi produk dan pesanan simulasi untuk pengembangan lokal.'

    def handle(self, *args, **options):
        produk_by_name = {}
        for data in PRODUK:
            produk, _ = Produk.objects.update_or_create(
                nama=data['nama'],
                defaults=data,
            )
            produk_by_name[produk.nama] = produk

        for data in PESANAN_CONTOH:
            nama_produk = data['produk']
            Pesanan.objects.update_or_create(
                nama_pemesan=data['nama_pemesan'],
                nomor_whatsapp=data['nomor_whatsapp'],
                defaults={
                    'produk': produk_by_name[nama_produk],
                    'jenis': data['jenis'],
                    'nama_pemesan': data['nama_pemesan'],
                    'nomor_whatsapp': data['nomor_whatsapp'],
                    'alamat': data['alamat'],
                    'jumlah': data['jumlah'],
                    'catatan': data['catatan'],
                    'deskripsi_custom': data['deskripsi_custom'],
                    'status': data['status'],
                },
            )

        self.stdout.write(
            self.style.SUCCESS(
                f'{len(PRODUK)} produk dan {len(PESANAN_CONTOH)} pesanan simulasi siap.'
            )
        )
