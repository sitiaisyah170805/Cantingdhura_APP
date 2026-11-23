from django.shortcuts import render


def home(request):
	# Data produk berikut hanya untuk simulasi dan demo.
	products = [
		{
			"name": "Laut Senja",
			"kind": "Batik Tulis",
			"category": "tulis",
			"price": "Rp 295.000",
			"motif": "laut",
			"butuh_dp": True,
		},
		{
			"name": "Kembang Pesisir",
			"kind": "Batik Cap",
			"category": "cap",
			"price": "Rp 125.000",
			"motif": "kembang",
			"butuh_dp": False,
		},
		{
			"name": "Ranting Sagara",
			"kind": "Batik Tulis",
			"category": "tulis",
			"price": "Rp 320.000",
			"motif": "ranting",
			"butuh_dp": True,
		},
		{
			"name": "Pucuk Madura",
			"kind": "Batik Cap",
			"category": "cap",
			"price": "Rp 110.000",
			"motif": "pucuk",
			"butuh_dp": False,
		},
		{
			"name": "Bunga Karapan",
			"kind": "Batik Tulis",
			"category": "tulis",
			"price": "Rp 270.000",
			"motif": "bunga",
			"butuh_dp": True,
		},
		{
			"name": "Gelombang Pagi",
			"kind": "Batik Cap",
			"category": "cap",
			"price": "Rp 135.000",
			"motif": "gelombang",
			"butuh_dp": False,
		},
	]
	return render(request, "core/home.html", {"products": products})
