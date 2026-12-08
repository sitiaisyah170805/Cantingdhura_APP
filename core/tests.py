from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Pesanan, Produk


class HomePageTests(TestCase):
	def test_home_shows_products_from_database(self):
		tulis = Produk.objects.create(
			nama="Laut Senja",
			jenis="Batik Tulis",
			motif="Laut Senja",
			harga="295000",
			minimal_dp=35,
		)
		Produk.objects.create(
			nama="Kembang Pesisir",
			jenis="Batik Cap",
			motif="Kembang Pesisir",
			harga="125000",
			gambar="https://example.com/kembang.jpg",
		)

		response = self.client.get('/')

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, 'Cantingdhurâ')
		self.assertContains(response, 'Batik Tulis')
		self.assertContains(response, 'Batik Cap')
		self.assertEqual(len(response.context['products']), 2)
		self.assertContains(response, 'data-category="tulis"')
		self.assertContains(response, 'data-category="cap"')
		self.assertContains(response, 'data-search="laut senja batik tulis laut senja"')
		self.assertContains(response, 'Rp 295.000')
		self.assertContains(response, 'Min. DP 35%')
		self.assertContains(response, 'src="https://example.com/kembang.jpg"')
		self.assertEqual(response.content.decode().count('Min. DP '), 1)
		self.assertContains(response, reverse('detail_produk', kwargs={'pk': tulis.pk}))
		self.assertContains(response, reverse('pesananku'))

		tulis.nama = "Laut Senja Diperbarui"
		tulis.save()
		updated_response = self.client.get('/')
		self.assertContains(updated_response, 'Laut Senja Diperbarui')
		self.assertNotContains(updated_response, 'data-search="laut senja batik tulis laut senja"')


class DashboardTests(TestCase):
	def buat_pesanan(self, status, total, dp):
		return Pesanan.objects.create(
			produk=None,
			jenis='custom',
			nama_pemesan='Pemesan Simulasi',
			nomor_whatsapp='081234567890',
			alamat='Alamat Simulasi',
			jumlah=1,
			total_harga=total,
			jumlah_dp=dp,
			status=status,
		)

	def test_dashboard_requires_staff_access(self):
		url = reverse('dashboard')

		anonymous_response = self.client.get(url)
		self.assertEqual(anonymous_response.status_code, 302)
		self.assertIn('/admin/login/', anonymous_response.url)

		user = User.objects.create_user(
			username='pembeli',
			password='password-simulasi',
		)
		self.client.force_login(user)
		non_staff_response = self.client.get(url)
		self.assertEqual(non_staff_response.status_code, 302)
		self.assertIn('/admin/login/', non_staff_response.url)

	def test_dashboard_shows_database_kpis_and_status_chart_for_staff(self):
		self.buat_pesanan('Menunggu DP', 100000, 50000)
		self.buat_pesanan('DP Diterima', 200000, 100000)
		self.buat_pesanan('Diproses', 300000, 150000)
		self.buat_pesanan('Selesai', 400000, 200000)
		self.buat_pesanan('Selesai', 500000, 250000)
		user = User.objects.create_user(
			username='pengelola',
			password='password-simulasi',
			is_staff=True,
		)
		self.client.force_login(user)

		response = self.client.get(reverse('dashboard'))

		self.assertEqual(response.status_code, 200)
		self.assertEqual(response.context['jumlah_pesanan'], 5)
		self.assertEqual(response.context['total_nilai_display'], 'Rp 1.500.000')
		self.assertEqual(response.context['total_dp_display'], 'Rp 750.000')
		self.assertEqual(response.context['persentase_selesai'], 40.0)
		self.assertEqual(
			{item['label']: item['jumlah'] for item in response.context['status_pesanan']},
			{
				'Menunggu DP': 1,
				'DP Diterima': 1,
				'Diproses': 1,
				'Selesai': 2,
				'Dibatalkan': 0,
			},
		)
		self.assertContains(response, 'Data simulasi')
		self.assertContains(response, 'Jumlah pesanan per status')
		self.assertContains(response, reverse('dashboard'))

	def test_dashboard_handles_empty_order_table(self):
		user = User.objects.create_user(
			username='pengelola-kosong',
			password='password-simulasi',
			is_staff=True,
		)
		self.client.force_login(user)

		response = self.client.get(reverse('dashboard'))

		self.assertEqual(response.status_code, 200)
		self.assertEqual(response.context['jumlah_pesanan'], 0)
		self.assertEqual(response.context['total_nilai_display'], 'Rp 0')
		self.assertEqual(response.context['total_dp_display'], 'Rp 0')
		self.assertEqual(response.context['persentase_selesai'], 0)


class ProductDetailTests(TestCase):
	def test_detail_page_shows_product(self):
		produk = Produk.objects.create(
			nama="Motif Pesisir",
			jenis="Batik Tulis",
			motif="Kembang Pesisir",
			harga="295000",
			deskripsi="Batik tulis khas pesisir.",
		)

		response = self.client.get(reverse('detail_produk', kwargs={'pk': produk.pk}))

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, produk.nama)
		self.assertContains(response, reverse('pesananku'))

	def test_detail_page_returns_404_for_missing_product(self):
		response = self.client.get(reverse('detail_produk', kwargs={'pk': 999999}))

		self.assertEqual(response.status_code, 404)


class PesananTests(TestCase):
	def setUp(self):
		self.produk = Produk.objects.create(
			nama="Laut Senja",
			jenis="Batik Tulis",
			motif="Laut Senja",
			harga="295000.00",
		)

	def test_valid_form_saves_order_with_half_payment(self):
		response = self.client.post(
			reverse('pesan_produk', kwargs={'pk': self.produk.pk}),
			{
				'nama_pemesan': 'Aisyah',
				'nomor_whatsapp': '081234567890',
				'alamat': 'Jl. Melati No. 5',
				'jumlah': 2,
				'catatan': 'Dikirim sore',
			},
		)

		pesanan = Pesanan.objects.get()
		self.assertRedirects(response, reverse('detail_pesanan', kwargs={'pk': pesanan.pk}))
		self.assertEqual(pesanan.produk, self.produk)
		self.assertEqual(pesanan.jenis, 'biasa')
		self.assertEqual(pesanan.total_harga, 590000)
		self.assertEqual(pesanan.jumlah_dp, 295000)
		self.assertEqual(pesanan.status, 'Menunggu DP')

	def test_invalid_form_is_rejected(self):
		response = self.client.post(
			reverse('pesan_produk', kwargs={'pk': self.produk.pk}),
			{
				'nama_pemesan': '',
				'nomor_whatsapp': '123abc',
				'alamat': '',
				'jumlah': 0,
			},
		)

		self.assertEqual(response.status_code, 200)
		self.assertEqual(Pesanan.objects.count(), 0)
		self.assertContains(response, 'Nama wajib diisi.')
		self.assertContains(response, 'Nomor WhatsApp harus berupa 9 sampai 15 digit angka.')
		self.assertContains(response, 'Alamat wajib diisi.')
		self.assertContains(response, 'Jumlah minimal 1.')

	def test_empty_form_shows_required_errors(self):
		response = self.client.post(
			reverse('pesan_produk', kwargs={'pk': self.produk.pk}),
			{},
		)

		self.assertEqual(response.status_code, 200)
		self.assertEqual(Pesanan.objects.count(), 0)
		self.assertContains(response, 'Nama wajib diisi.')
		self.assertContains(response, 'Nomor WhatsApp wajib diisi.')
		self.assertContains(response, 'Alamat wajib diisi.')

	def test_custom_form_saves_custom_description(self):
		response = self.client.post(
			reverse('pesan_custom', kwargs={'pk': self.produk.pk}),
			{
				'nama_pemesan': 'Aisyah',
				'nomor_whatsapp': '081234567890',
				'alamat': 'Jl. Melati No. 5',
				'jumlah': 1,
				'deskripsi_custom': 'Motif bunga, kain katun',
			},
		)

		pesanan = Pesanan.objects.get()
		self.assertEqual(response.status_code, 302)
		self.assertEqual(pesanan.jenis, 'custom')
		self.assertEqual(pesanan.deskripsi_custom, 'Motif bunga, kain katun')

	def test_order_summary_shows_order_data(self):
		pesanan = Pesanan.objects.create(
			produk=self.produk,
			jenis='biasa',
			nama_pemesan='Aisyah',
			nomor_whatsapp='081234567890',
			alamat='Jl. Melati No. 5',
			jumlah=2,
		)

		response = self.client.get(
			reverse('detail_pesanan', kwargs={'pk': pesanan.pk})
		)

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, 'Laut Senja')
		self.assertContains(response, 'Aisyah')
		self.assertContains(response, 'Rp 590.000')
		self.assertContains(response, 'Rp 295.000')
		self.assertContains(response, 'Menunggu DP')
		self.assertContains(response, reverse('bayar_dp', kwargs={'pk': pesanan.pk}))

	def test_payment_page_shows_order_and_dp_amount(self):
		pesanan = Pesanan.objects.create(
			produk=self.produk,
			jenis='biasa',
			nama_pemesan='Aisyah',
			nomor_whatsapp='081234567890',
			alamat='Jl. Melati No. 5',
			jumlah=2,
		)

		response = self.client.get(reverse('bayar_dp', kwargs={'pk': pesanan.pk}))

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, f'#{pesanan.pk}')
		self.assertContains(response, 'Laut Senja')
		self.assertContains(response, 'Rp 295.000')
		self.assertContains(response, 'QRIS Simulasi')
		self.assertContains(response, 'Saya Sudah Bayar')

	def test_payment_post_updates_pending_order(self):
		pesanan = Pesanan.objects.create(
			produk=self.produk,
			jenis='biasa',
			nama_pemesan='Aisyah',
			nomor_whatsapp='081234567890',
			alamat='Jl. Melati No. 5',
			jumlah=2,
		)

		response = self.client.post(reverse('bayar_dp', kwargs={'pk': pesanan.pk}))

		pesanan.refresh_from_db()
		self.assertRedirects(response, reverse('detail_pesanan', kwargs={'pk': pesanan.pk}))
		self.assertEqual(pesanan.status, 'DP Diterima')

	def test_second_payment_post_does_not_change_paid_order(self):
		pesanan = Pesanan.objects.create(
			produk=self.produk,
			jenis='biasa',
			nama_pemesan='Aisyah',
			nomor_whatsapp='081234567890',
			alamat='Jl. Melati No. 5',
			jumlah=2,
		)

		self.client.post(reverse('bayar_dp', kwargs={'pk': pesanan.pk}))
		response = self.client.post(reverse('bayar_dp', kwargs={'pk': pesanan.pk}))

		pesanan.refresh_from_db()
		self.assertEqual(response.status_code, 200)
		self.assertContains(response, 'DP sudah diterima')
		self.assertEqual(pesanan.status, 'DP Diterima')
		summary = self.client.get(reverse('detail_pesanan', kwargs={'pk': pesanan.pk}))
		self.assertContains(summary, 'DP sudah diterima')
		self.assertNotContains(summary, reverse('bayar_dp', kwargs={'pk': pesanan.pk}))

	def test_payment_page_returns_404_for_missing_order(self):
		response = self.client.get(reverse('bayar_dp', kwargs={'pk': 999999}))

		self.assertEqual(response.status_code, 404)

	def test_tracking_search_shows_matching_order(self):
		pesanan = Pesanan.objects.create(
			produk=self.produk,
			jenis='biasa',
			nama_pemesan='Aisyah',
			nomor_whatsapp='081234567890',
			alamat='Jl. Melati No. 5',
			jumlah=2,
		)

		response = self.client.get(
			reverse('pesananku'),
			{'nomor_whatsapp': '081234567890'},
		)

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, f'Pesanan #{pesanan.pk}')
		self.assertContains(response, 'Laut Senja')
		self.assertContains(response, 'Rp 590.000')
		self.assertContains(response, reverse('detail_pesanan', kwargs={'pk': pesanan.pk}))

	def test_tracking_search_shows_empty_message_when_no_orders_match(self):
		response = self.client.get(
			reverse('pesananku'),
			{'nomor_whatsapp': '081111111111'},
		)

		self.assertContains(response, 'Belum ada pesanan dengan nomor ini')

	def test_tracking_search_normalizes_phone_prefixes_and_formatting(self):
		pesanan = Pesanan.objects.create(
			produk=self.produk,
			jenis='biasa',
			nama_pemesan='Aisyah',
			nomor_whatsapp='08 1234-567-890',
			alamat='Jl. Melati No. 5',
			jumlah=1,
		)

		for nomor in ('+62 812-3456-7890', '6281234567890', '081234567890'):
			with self.subTest(nomor=nomor):
				response = self.client.get(
					reverse('pesananku'),
					{'nomor_whatsapp': nomor},
				)
				self.assertContains(response, f'Pesanan #{pesanan.pk}')
				self.assertNotContains(response, 'Belum ada pesanan dengan nomor ini')

	def test_tracking_search_requires_a_phone_number(self):
		response = self.client.get(
			reverse('pesananku'),
			{'nomor_whatsapp': ' - '},
		)

		self.assertContains(response, 'Nomor WhatsApp wajib diisi.')
		self.assertNotContains(response, 'Belum ada pesanan dengan nomor ini')

	def test_tracking_orders_are_sorted_newest_first(self):
		older = Pesanan.objects.create(
			produk=self.produk,
			jenis='biasa',
			nama_pemesan='Pemesan Lama',
			nomor_whatsapp='081234567890',
			alamat='Alamat',
			jumlah=1,
		)
		newer = Pesanan.objects.create(
			produk=self.produk,
			jenis='custom',
			nama_pemesan='Pemesan Baru',
			nomor_whatsapp='081234567890',
			alamat='Alamat',
			jumlah=1,
		)
		Pesanan.objects.filter(pk=older.pk).update(
			dibuat_pada=timezone.now() - timedelta(days=1)
		)

		response = self.client.get(
			reverse('pesananku'),
			{'nomor_whatsapp': '081234567890'},
		)

		self.assertEqual(
			[item['pesanan'].pk for item in response.context['pesanan_list']],
			[newer.pk, older.pk],
		)

	def test_summary_shows_progress_for_status_and_badge_when_cancelled(self):
		pesanan = Pesanan.objects.create(
			produk=self.produk,
			jenis='biasa',
			nama_pemesan='Aisyah',
			nomor_whatsapp='081234567890',
			alamat='Jl. Melati No. 5',
			jumlah=1,
			status='Diproses',
		)

		response = self.client.get(
			reverse('detail_pesanan', kwargs={'pk': pesanan.pk})
		)

		self.assertContains(response, 'status-step--complete', count=2)
		self.assertContains(response, 'class="status-step status-step--current" aria-current="step"')
		self.assertContains(response, 'status-step--upcoming')
		self.assertContains(response, 'Menunggu DP')
		self.assertContains(response, 'DP Diterima')
		self.assertContains(response, 'Diproses')
		self.assertContains(response, 'Selesai')

		pesanan.status = 'Dibatalkan'
		pesanan.save()
		cancelled_response = self.client.get(
			reverse('detail_pesanan', kwargs={'pk': pesanan.pk})
		)
		self.assertContains(cancelled_response, 'Dibatalkan')
		self.assertNotContains(cancelled_response, 'status-timeline')
