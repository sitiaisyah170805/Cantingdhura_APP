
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
