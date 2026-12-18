
import re
import json
from pathlib import Path

from django.shortcuts import get_object_or_404, redirect, render
from django.utils.text import slugify

from .forms import PesananForm
from .models import Pesanan, Produk


MOTIF_CLASSES = {
    "laut senja": "laut",
    "kembang pesisir": "kembang",
    "ranting sagara": "ranting",
    "pucuk madura": "pucuk",
    "bunga karapan": "bunga",
    "gelombang pagi": "gelombang",
}


def format_rupiah(amount):
    return f"Rp {format(amount, ',.0f').replace(',', '.')}"


def normalize_nomor_whatsapp(value):
    nomor = re.sub(r'[\s-]+', '', value)
    if nomor.startswith('+62'):
        return '0' + nomor[3:]
    if nomor.startswith('62'):
        return '0' + nomor[2:]
    return nomor


def home(request):
    products = []
    for produk in Produk.objects.all():
        jenis_tulis = produk.jenis == "Batik Tulis"
        products.append({
            "id": produk.pk,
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


def detail_produk(request, pk):
    produk = get_object_or_404(Produk, pk=pk)
    motif_key = produk.motif.strip().casefold()
    motif_class = MOTIF_CLASSES.get(motif_key, slugify(produk.motif) or "default")
    return render(request, "core/detail_produk.html", {
        "product": produk,
        "motif_class": motif_class,
        "harga_display": f"Rp {format(produk.harga, ',.0f').replace(',', '.')}",
    })


def form_pesanan(request, pk, jenis):
    produk = get_object_or_404(Produk, pk=pk)
    if jenis not in ('biasa', 'custom'):
        raise ValueError(f'Jenis pesanan tidak dikenal: {jenis}')

    form = PesananForm(
        request.POST if request.method == 'POST' else None,
        produk=produk,
        jenis=jenis,
    )
    if request.method == 'POST' and form.is_valid():
        pesanan = form.save()
        return redirect('detail_pesanan', pk=pesanan.pk)

    return render(request, 'core/form_pesanan.html', {
        'product': produk,
        'form': form,
        'jenis_pesanan': jenis,
        'harga_display': format_rupiah(produk.harga),
    })


def detail_pesanan(request, pk):
    pesanan = get_object_or_404(Pesanan, pk=pk)
    status_tahapan = ('Menunggu DP', 'DP Diterima', 'Diproses', 'Selesai')
    status_steps = []
    if pesanan.status in status_tahapan:
        current_step = status_tahapan.index(pesanan.status)
        status_steps = [
            {
                'label': label,
                'state': 'complete' if index < current_step else (
                    'current' if index == current_step else 'upcoming'
                ),
            }
            for index, label in enumerate(status_tahapan)
        ]
    return render(request, 'core/detail_pesanan.html', {
        'pesanan': pesanan,
        'total_display': format_rupiah(pesanan.total_harga),
        'dp_display': format_rupiah(pesanan.jumlah_dp),
        'status_steps': status_steps,
    })


def bayar_dp(request, pk):
    pesanan = get_object_or_404(Pesanan, pk=pk)
    if request.method == 'POST':
        updated = Pesanan.objects.filter(
            pk=pk,
            status='Menunggu DP',
        ).update(status='DP Diterima')
        if updated:
            return redirect('detail_pesanan', pk=pk)
        pesanan.refresh_from_db()

    return render(request, 'core/bayar_dp.html', {
        'pesanan': pesanan,
        'nama_produk': pesanan.produk.nama if pesanan.produk else 'Pesanan custom',
        'dp_display': format_rupiah(pesanan.jumlah_dp),
        'dp_sudah_diterima': pesanan.status != 'Menunggu DP',
    })


def pesananku(request):
    nomor_input = request.GET.get('nomor_whatsapp', '')
    sudah_mencari = 'nomor_whatsapp' in request.GET
    pesanan_list = []
    pesan_error = ''
    pesan_kosong = False

    if sudah_mencari:
        nomor_dicari = normalize_nomor_whatsapp(nomor_input)
        if not nomor_dicari:
            pesan_error = 'Nomor WhatsApp wajib diisi.'
        else:
            pesanan_list = []
            for pesanan in Pesanan.objects.select_related('produk').order_by(
                '-dibuat_pada',
                '-pk',
            ):
                if normalize_nomor_whatsapp(pesanan.nomor_whatsapp) == nomor_dicari:
                    pesanan_list.append({
                        'pesanan': pesanan,
                        'total_display': format_rupiah(pesanan.total_harga),
                        'dp_display': format_rupiah(pesanan.jumlah_dp),
                    })
            pesan_kosong = not pesanan_list

    return render(request, 'core/pesananku.html', {
        'nomor_input': nomor_input,
        'sudah_mencari': sudah_mencari,
        'pesanan_list': pesanan_list,
        'pesan_error': pesan_error,
        'pesan_kosong': pesan_kosong,
    })


def rekomendasi_harga(request):
    saw_data_path = (
        Path(__file__).resolve().parent
        / "data"
        / "saw_rekomendasi.json"
    )

    with saw_data_path.open(encoding="utf-8") as file:
        data = json.load(file)

    kriteria = data["kriteria"]
    alternatif = data["alternatif"]
    hasil = []

    for alternatif_data in alternatif:
        skor = 0

        for kriteria_data in kriteria:
            kode = kriteria_data["kode"]
            nilai = alternatif_data["nilai"][kode]

            semua_nilai = [
                item["nilai"][kode]
                for item in alternatif
            ]

            if kriteria_data["jenis"] == "benefit":
                nilai_normalisasi = nilai / max(semua_nilai)
            else:
                nilai_normalisasi = min(semua_nilai) / nilai

            skor += kriteria_data["bobot"] * nilai_normalisasi

        kategori = (
            "Atas" if skor >= 0.80
            else "Menengah" if skor >= 0.65
            else "Dasar"
        )

        hasil.append({
            "nama": alternatif_data["nama"],
            "skor": round(skor, 3),
            "kategori": kategori,
        })

    hasil.sort(key=lambda item: item["skor"], reverse=True)

    return render(
        request,
        "core/rekomendasi_harga.html",
        {
            "hasil": hasil,
            "kriteria": kriteria,
            "keterangan": data["keterangan"],
        },
    )
