
from decimal import Decimal, ROUND_HALF_UP

from django.core.validators import MinValueValidator
from django.db import models


class Produk(models.Model):
    JENIS_BATIK = [
        ('Batik Tulis', 'Batik Tulis'),
        ('Batik Cap', 'Batik Cap'),
    ]

    nama = models.CharField(max_length=100)
    jenis = models.CharField(max_length=50, choices=JENIS_BATIK)
    motif = models.CharField(max_length=100)
    harga = models.DecimalField(max_digits=12, decimal_places=2)
    gambar = models.CharField(max_length=255, blank=True)
    deskripsi = models.TextField(blank=True)
    minimal_dp = models.PositiveIntegerField(default=50)

    def __str__(self):
        return self.nama


class Pesanan(models.Model):
    JENIS_PESANAN = [
        ('biasa', 'Biasa'),
        ('custom', 'Custom'),
    ]
    STATUS_PESANAN = [
        ('Menunggu DP', 'Menunggu DP'),
        ('DP Diterima', 'DP Diterima'),
        ('Diproses', 'Diproses'),
        ('Selesai', 'Selesai'),
        ('Dibatalkan', 'Dibatalkan'),
    ]

    produk = models.ForeignKey(
        Produk,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='pesanan',
    )
    jenis = models.CharField(max_length=10, choices=JENIS_PESANAN)
    nama_pemesan = models.CharField(max_length=100)
    nomor_whatsapp = models.CharField(max_length=15)
    alamat = models.TextField()
    jumlah = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    catatan = models.TextField(blank=True)
    deskripsi_custom = models.TextField(blank=True)
    total_harga = models.DecimalField(max_digits=22, decimal_places=2, default=Decimal('0.00'))
    jumlah_dp = models.DecimalField(max_digits=22, decimal_places=2, default=Decimal('0.00'))
    status = models.CharField(
        max_length=20,
        choices=STATUS_PESANAN,
        default='Menunggu DP',
    )
    dibuat_pada = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if self.produk_id:
            self.total_harga = Decimal(self.produk.harga) * self.jumlah
            self.jumlah_dp = (self.total_harga / Decimal('2')).quantize(
                Decimal('0.01'),
                rounding=ROUND_HALF_UP,
            )
        super().save(*args, **kwargs)

    def __str__(self):
        return f'Pesanan {self.pk} - {self.nama_pemesan}'
