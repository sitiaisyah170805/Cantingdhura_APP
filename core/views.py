from django.shortcuts import render
from django.utils.text import slugify

from .models import Produk


MOTIF_CLASSES = {
	"laut senja": "laut",
	"kembang pesisir": "kembang",
	"ranting sagara": "ranting",
	"pucuk madura": "pucuk",
	"bunga karapan": "bunga",
	"gelombang pagi": "gelombang",
}


def home(request):
	products = []
	for produk in Produk.objects.all():
		jenis_tulis = produk.jenis == "Batik Tulis"
		products.append({
			"nama": produk.nama,
			"jenis": produk.jenis,
			"kategori": "tulis" if jenis_tulis else "cap",
			"motif": produk.motif,
			"motif_class": MOTIF_CLASSES.get(
				produk.motif.strip().casefold(),
				slugify(produk.motif) or "default",
			),
			"harga_display": f"Rp {format(produk.harga, ',.0f').replace(',', '.')}",
			"gambar": produk.gambar,
			"minimal_dp": produk.minimal_dp,
			"butuh_dp": jenis_tulis,
		})
	return render(request, "core/home.html", {"products": products})
