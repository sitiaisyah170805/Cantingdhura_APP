from django.test import TestCase


class HomePageTests(TestCase):
	def test_home_shows_simulated_catalog(self):
		response = self.client.get('/')

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, 'Cantingdhurâ')
		self.assertNotContains(response, 'Pesanan custom: bayar DP 50% di awal, sisanya saat batik selesai.')
		self.assertNotContains(response, 'Data simulasi')
		self.assertNotContains(response, 'Harga simulasi')
		self.assertContains(response, 'Batik Tulis')
		self.assertContains(response, 'Batik Cap')
		self.assertEqual(len(response.context['products']), 6)
		products = response.context['products']
		self.assertTrue(all(product['butuh_dp'] for product in products if product['kind'] == 'Batik Tulis'))
		self.assertTrue(all(not product['butuh_dp'] for product in products if product['kind'] == 'Batik Cap'))
		self.assertEqual(response.content.decode().count('Min. DP 50%'), 3)
