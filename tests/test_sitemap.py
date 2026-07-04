import unittest

from app import app


class SitemapTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()
        self.client.testing = True

    def test_sitemap_xml_is_served(self):
        response = self.client.get("/sitemap.xml")

        self.assertEqual(response.status_code, 200)
        self.assertIn("<?xml", response.get_data(as_text=True))
        self.assertIn("https://example.com/", response.get_data(as_text=True))
        self.assertIn("/products", response.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
http://localhost:5000/sitemap.xml
