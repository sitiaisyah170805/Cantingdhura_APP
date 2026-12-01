
from django.contrib import admin
from .models import Pesanan, Produk

admin.site.register(Produk)


@admin.register(Pesanan)
class PesananAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'nama_pemesan',
        'jenis',
        'produk',
        'jumlah',
        'total_harga',
        'jumlah_dp',
        'status',
        'dibuat_pada',
    )
    list_filter = ('jenis', 'status', 'dibuat_pada')
    search_fields = ('nama_pemesan', 'nomor_whatsapp', 'produk__nama')
    readonly_fields = ('total_harga', 'jumlah_dp', 'dibuat_pada')
