"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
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
    path('segmen/', segmen_pelanggan, name='segmen_pelanggan'),
    path('admin/', admin.site.urls),
]
