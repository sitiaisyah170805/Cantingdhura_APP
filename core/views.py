
import json
from pathlib import Path
import re
from decimal import Decimal
from urllib.parse import quote

from django.contrib.admin.views.decorators import staff_member_required
from django.conf import settings
from django.db.models import Count, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.templatetags.static import static
from django.utils.text import slugify

from .forms import PesananForm
from .models import Pesanan, Produk


SEGMEN_DATA_PATH = Path(__file__).resolve().parent / "data" / "segmen_kmeans.json"


MOTIF_CLASSES = {
    "laut senja": "laut",
    "kembang pesisir": "kembang",
    "ranting sagara": "ranting",
    "pucuk madura": "pucuk",
    "bunga karapan": "bunga",
    "gelombang pagi": "gelombang",
    "sekar melati": "sekar",
    "tanjung bumi": "tanjung",
}

MOTIF_IMAGES = {
    "laut senja": "core/image/motif-laut-senja.svg",
    "kembang pesisir": "core/image/motif-kembang-pesisir.svg",
    "ranting sagara": "core/image/motif-ranting-sagara.svg",
    "pucuk madura": "core/image/motif-pucuk-madura.svg",
    "bunga karapan": "core/image/motif-bunga-karapan.svg",
    "gelombang pagi": "core/image/motif-gelombang-pagi.svg",
    "sekar melati": "core/image/motif-sekar-melati.svg",
    "tanjung bumi": "core/image/motif-tanjung-bumi.svg",
}

DEFAULT_MOTIF_IMAGE = "core/image/placeholder-motif-batik.svg"


def resolve_product_image(produk):
    gambar = (produk.gambar or "").strip()
    if gambar:
        if gambar.startswith(("http://", "https://", "/")):
            return gambar
        return static(gambar)

    motif_key = produk.motif.strip().casefold()
    return static(MOTIF_IMAGES.get(motif_key, DEFAULT_MOTIF_IMAGE))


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
            "gambar": resolve_product_image(produk),
        })

    return render(request, "core/home.html", {"products": products})


@staff_member_required(login_url='admin:login')
def dashboard(request):
    ringkasan = Pesanan.objects.aggregate(
        jumlah=Count('pk'),
        total=Sum('total_harga'),
        dp=Sum('jumlah_dp'),
    )

    motif_terlaris = (
        Pesanan.objects
        .filter(produk__isnull=False)
        .exclude(status='Dibatalkan')
        .values('produk__motif')
        .annotate(total=Sum('jumlah'))
        .order_by('-total', 'produk__motif')
        .first()
    )

    jumlah_per_status = dict(
        Pesanan.objects.values('status')
        .annotate(jumlah=Count('pk'))
        .values_list('status', 'jumlah')
    )

    pilihan_status = list(Pesanan.STATUS_PESANAN)

    status_tambahan = (
        (status, status)
        for status in jumlah_per_status
        if status not in dict(pilihan_status)
    )

    pilihan_status.extend(status_tambahan)
    jumlah_maksimal = max(jumlah_per_status.values(), default=0)
    status_pesanan = []

    for status, label in pilihan_status:
        jumlah = jumlah_per_status.get(status, 0)
        status_pesanan.append({
            'label': label,
            'jumlah': jumlah,
            'lebar': jumlah / jumlah_maksimal * 100 if jumlah_maksimal else 0,
        })

    jumlah_pesanan = ringkasan['jumlah']
    jumlah_selesai = jumlah_per_status.get('Selesai', 0)

    persentase_selesai = (
        round(jumlah_selesai / jumlah_pesanan * 100, 1)
        if jumlah_pesanan else 0
    )

    return render(request, 'core/dashboard.html', {
        'jumlah_pesanan': jumlah_pesanan,
        'total_nilai_display': format_rupiah(
            ringkasan['total'] or Decimal('0.00')
        ),
        'total_dp_display': format_rupiah(
            ringkasan['dp'] or Decimal('0.00')
        ),
        'persentase_selesai': persentase_selesai,
        'status_pesanan': status_pesanan,
        'nama_motif_terlaris': (
            motif_terlaris['produk__motif'] if motif_terlaris else '-'
        ),
        'jumlah_lembar_terlaris': (
            motif_terlaris['total'] if motif_terlaris else 0
        ),
    })


def detail_produk(request, pk):
    produk = get_object_or_404(Produk, pk=pk)
    motif_key = produk.motif.strip().casefold()

    motif_class = MOTIF_CLASSES.get(
        motif_key,
        slugify(produk.motif) or "default",
    )

    pesan_whatsapp = f"Halo, saya ingin bertanya tentang {produk.nama}."

    return render(request, "core/detail_produk.html", {
        "product": produk,
        "motif_class": motif_class,
        "gambar_url": resolve_product_image(produk),
        "harga_display": f"Rp {format(produk.harga, ',.0f').replace(',', '.')}",
        "wa_penjual_url": (
            f"https://wa.me/{settings.NOMOR_WA_PENJUAL}?text={quote(pesan_whatsapp, safe='')}"
        ),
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
        'dp_dibatalkan': pesanan.status == 'Dibatalkan',
        'dp_sudah_diterima': pesanan.status not in ('Menunggu DP', 'Dibatalkan'),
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


@staff_member_required(login_url='admin:login')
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


def format_decimal_id(value):
    return f"{float(value):.2f}".replace(".", ",")


def segmen_pelanggan(request):
    with SEGMEN_DATA_PATH.open(encoding="utf-8") as file:
        data = json.load(file)

    raw_segments = data.get("segmen", [])
    total_pelanggan = sum(
        item["jumlah_pelanggan"] for item in raw_segments
    )

    raw_silhouette = data.get("silhouette_score")
    silhouette_score = (
        format_decimal_id(raw_silhouette)
        if raw_silhouette is not None else "-"
    )

    segments = []

    for index, item in enumerate(raw_segments, start=1):
        persentase = (
            item["jumlah_pelanggan"] / total_pelanggan * 100
            if total_pelanggan else 0
        )

        segments.append({
            "urutan": index,
            "nama": item["nama"],
            "slug": slugify(item["nama"]),
            "jumlah_pelanggan": item["jumlah_pelanggan"],
            "persentase_display": f"{persentase:.1f}".replace(".", ",") + "%",
            "frekuensi_display": format_decimal_id(item["rata_rata_frekuensi"]),
            "transaksi_display": f"Rp{format(item['rata_rata_transaksi'], ',.0f').replace(',', '.')}",
            "recency_display": f"{format_decimal_id(item['rata_rata_recency'])} hari",
            "rekomendasi": item["rekomendasi"],
        })

    return render(request, "core/segmen_pelanggan.html", {
        "metode": data.get("metode", "K-Means"),
        "jumlah_klaster": data.get("jumlah_klaster", len(segments)),
        "silhouette_score": silhouette_score,
        "keterangan": data.get("keterangan", ""),
        "total_pelanggan": total_pelanggan,
        "segments": segments,
    })
