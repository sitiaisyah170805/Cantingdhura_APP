from django.contrib import admin
from django.urls import path
from core.views import (
    bayar_dp,
    dashboard,
    detail_pesanan,
    detail_produk,
    form_pesanan,
    home,
    pesananku,
    rekomendasi_harga,
    segmen_pelanggan,
)

urlpatterns = [
    path('', home, name='home'),
    path('dashboard/', dashboard, name='dashboard'),
    path('produk/<int:pk>/', detail_produk, name='detail_produk'),
    path('produk/<int:pk>/pesan/', form_pesanan, {'jenis': 'biasa'}, name='pesan_produk'),
    path('produk/<int:pk>/pesan-custom/', form_pesanan, {'jenis': 'custom'}, name='pesan_custom'),
    path('pesanan/<int:pk>/', detail_pesanan, name='detail_pesanan'),
    path('pesanan/<int:pk>/bayar/', bayar_dp, name='bayar_dp'),
    path('pesananku/', pesananku, name='pesananku'),
    path('rekomendasi-harga/', rekomendasi_harga, name='rekomendasi_harga'),
    path('segmen/', segmen_pelanggan, name='segmen_pelanggan'),
    path('admin/', admin.site.urls),
]