import unittest
from unittest.mock import patch, MagicMock
from flask import Flask
import requests
from src.routes.insights import insights_bp

class TestInsights(unittest.TestCase):

    def setUp(self):
        self.app = Flask(__name__)
        self.app.register_blueprint(insights_bp)
        self.client = self.app.test_client()

    @patch("requests.get")
    def test_fetch_insights_success(self, mock_requests_get):
        # Mock responses for requests.get
        mock_products_response = MagicMock()
        mock_products_response.status_code = 200
        mock_products_response.json.return_value = {"products": [{"id": 1, "title": "Test Product"}]}
        mock_products_response.raise_for_status.return_value = None

        mock_main_page_response = MagicMock()
        mock_main_page_response.status_code = 200
        mock_main_page_response.text = """
            <html>
            <body>
                <div class="product-card">
                    <h2 class="product-card__title">Hero Product 1</h2>
                    <span class="price-item--regular">$10.00</span>
                </div>
                <a href="/policies/privacy-policy">Privacy Policy</a>
                <a href="/policies/refund-policy">Refund Policy</a>
                <a href="/pages/faqs">FAQs</a>
                <a href="https://instagram.com/brand">Instagram</a>
                <p>Contact us at test@example.com or call 123-456-7890.</p>
                <a href="/pages/about-us">About Us</a>
                <a href="/apps/track-order">Track Order</a>
                <a href="/blogs/news">Blog</a>
            </body>
            </html>
        """
        mock_main_page_response.raise_for_status.return_value = None

        mock_privacy_page_response = MagicMock()
        mock_privacy_page_response.status_code = 200
        mock_privacy_page_response.text = "<div class=\"rte\">This is the privacy policy content.</div>"
        mock_privacy_page_response.raise_for_status.return_value = None

        mock_refund_page_response = MagicMock()
        mock_refund_page_response.status_code = 200
        mock_refund_page_response.text = "<div class=\"rte\">This is the refund policy content.</div>"
        mock_refund_page_response.raise_for_status.return_value = None

        mock_faqs_page_response = MagicMock()
        mock_faqs_page_response.status_code = 200
        mock_faqs_page_response.text = """
            <html>
            <body>
                <details>
                    <summary>Q1: What is this?</summary>
                    <p>A1: This is an answer.</p>
                </details>
            </body>
            </html>
        """
        mock_faqs_page_response.raise_for_status.return_value = None

        mock_about_page_response = MagicMock()
        mock_about_page_response.status_code = 200
        mock_about_page_response.text = "<div class=\"rte\">This is about the brand.</div>"
        mock_about_page_response.raise_for_status.return_value = None

        mock_requests_get.side_effect = [
            mock_products_response,
            mock_main_page_response,
            mock_privacy_page_response,
            mock_refund_page_response,
            mock_faqs_page_response,
            mock_about_page_response
        ]

        response = self.client.get("/fetch_insights?website_url=http://example.com")
        self.assertEqual(response.status_code, 200)
        data = response.json

        self.assertIn("product_catalog", data)
        self.assertIn("hero_products", data)
        self.assertIn("privacy_policy", data)
        self.assertIn("return_refund_policies", data)
        self.assertIn("faqs", data)
        self.assertIn("social_handles", data)
        self.assertIn("contact_details", data)
        self.assertIn("about_brand", data)
        self.assertIn("important_links", data)

        self.assertEqual(data["product_catalog"], {"products": [{"id": 1, "title": "Test Product"}]})
        self.assertEqual(len(data["hero_products"]), 1)
        self.assertEqual(data["hero_products"][0]["title"], "Hero Product 1")
        self.assertIn("privacy policy content", data["privacy_policy"].lower())
        self.assertIn("refund policy content", data["return_refund_policies"].lower())
        self.assertEqual(len(data["faqs"]), 1)
        self.assertEqual(data["faqs"][0]["question"], "Q1: What is this?")
        self.assertEqual(data["social_handles"]["instagram"], "https://instagram.com/brand")
        self.assertIn("test@example.com", data["contact_details"]["emails"])
        self.assertIn("123-456-7890", data["contact_details"]["phone_numbers"])
        self.assertIn("about the brand", data["about_brand"].lower())
        self.assertIn("track-order", data["important_links"]["order_tracking"])
        self.assertIn("blog", data["important_links"]["blogs"])

    @patch("requests.get")
    def test_fetch_insights_website_not_found(self, mock_requests_get):
        mock_requests_get.side_effect = requests.exceptions.RequestException("404 Client Error: Not Found for url: http://example.com/products.json")
        response = self.client.get("/fetch_insights?website_url=http://example.com")
        self.assertEqual(response.status_code, 401)
        self.assertIn("Website not found", response.json["error"])

    @patch("requests.get")
    def test_fetch_insights_internal_error(self, mock_requests_get):
        mock_requests_get.side_effect = requests.exceptions.RequestException("Some other error")
        response = self.client.get("/fetch_insights?website_url=http://example.com")
        self.assertEqual(response.status_code, 500)
        self.assertIn("Internal server error", response.json["error"])

    def test_fetch_insights_missing_url(self):
        response = self.client.get("/fetch_insights")
        self.assertEqual(response.status_code, 400)
        self.assertIn("website_url parameter is missing", response.json["error"])

if __name__ == "__main__":
    unittest.main()


