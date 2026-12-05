from django.core.management.base import BaseCommand

from core.models import Pesanan, Produk


PRODUK = (
    {
        'nama': 'Laut Senja',
        'jenis': 'Batik Tulis',
        'motif': 'Laut Senja',
        'harga': '295000.00',
        'gambar': '',
        'deskripsi': 'Motif batik bernuansa laut dan senja',
        'minimal_dp': 50,
    },
    {
        'nama': 'Kembang Pesisir',
        'jenis': 'Batik Cap',
        'motif': 'Kembang Pesisir',
        'harga': '125000.00',
        'gambar': '',
        'deskripsi': '',
        'minimal_dp': 50,
    },
    {
        'nama': 'Ranting Sagara',
        'jenis': 'Batik Tulis',
        'motif': 'Ranting Sagara',
        'harga': '320000.00',
        'gambar': '',
        'deskripsi': '',
        'minimal_dp': 50,
    },
    {
        'nama': 'Pucuk Madura',
        'jenis': 'Batik Cap',
        'motif': 'Pucuk Madura',
        'harga': '110000.00',
        'gambar': '',
        'deskripsi': '',
        'minimal_dp': 50,
    },
    {
        'nama': 'Bunga Karapan',
        'jenis': 'Batik Tulis',
        'motif': 'Bunga Karapan',
        'harga': '270000.00',
        'gambar': '',
        'deskripsi': '',
        'minimal_dp': 50,
    },
    {
        'nama': 'Gelombang Pagi',
        'jenis': 'Batik Cap',
        'motif': 'Gelombang Pagi',
        'harga': '135000.00',
        'gambar': '',
        'deskripsi': '',
        'minimal_dp': 50,
    },
)

PESANAN_CONTOH = (
    {
        'nama_pemesan': 'Rina Contoh',
        'nomor_whatsapp': '081200000001',
        'produk': 'Laut Senja',
        'jumlah': 1,
        'status': 'Menunggu DP',
    },
    {
        'nama_pemesan': 'Budi Contoh',
        'nomor_whatsapp': '081200000002',
        'produk': 'Kembang Pesisir',
        'jumlah': 2,
        'status': 'DP Diterima',
    },
    {
        'nama_pemesan': 'Sari Contoh',
        'nomor_whatsapp': '081200000003',
        'produk': 'Ranting Sagara',
        'jumlah': 1,
        'status': 'Diproses',
    },
    {
        'nama_pemesan': 'Doni Contoh',
        'nomor_whatsapp': '081200000004',
        'produk': 'Bunga Karapan',
        'jumlah': 1,
        'status': 'Selesai',
    },
)


class Command(BaseCommand):
    help = 'Mengisi produk dan pesanan contoh untuk pengembangan lokal.'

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
                    'jenis': 'biasa',
                    'nama_pemesan': data['nama_pemesan'],
                    'nomor_whatsapp': data['nomor_whatsapp'],
                    'alamat': 'Alamat contoh, Kabupaten Pamekasan',
                    'jumlah': data['jumlah'],
                    'catatan': '',
                    'deskripsi_custom': '',
                    'status': data['status'],
                },
            )

        self.stdout.write(
            self.style.SUCCESS(
                f'{len(PRODUK)} produk dan {len(PESANAN_CONTOH)} pesanan contoh siap.'
            )
        )
