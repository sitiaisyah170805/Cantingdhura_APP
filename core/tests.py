from django.test import TestCase
from django.urls import reverse

from .models import Produk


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

		tulis.nama = "Laut Senja Diperbarui"
		tulis.save()
		updated_response = self.client.get('/')
		self.assertContains(updated_response, 'Laut Senja Diperbarui')
		self.assertNotContains(updated_response, 'data-search="laut senja batik tulis laut senja"')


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

	def test_detail_page_returns_404_for_missing_product(self):
		response = self.client.get(reverse('detail_produk', kwargs={'pk': 999999}))

		self.assertEqual(response.status_code, 404)
