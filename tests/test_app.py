import unittest

from app import app


class AppRouteTests(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_homepage_serves_single_page(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'id="user-form"', response.data)

    def test_favicon_is_available(self):
        response = self.client.get("/favicon.ico")
        status_code = response.status_code
        mimetype = response.mimetype
        response.close()

        self.assertEqual(status_code, 200)
        self.assertEqual(mimetype, "image/svg+xml")

    def test_api_unknown_path_returns_json_not_redirect(self):
        response = self.client.get("/api/unknown")

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json["error"], "API endpoint not found.")
        self.assertNotIn("Location", response.headers)

    def test_missing_page_returns_404_not_redirect(self):
        response = self.client.get("/unknown")

        self.assertEqual(response.status_code, 404)
        self.assertNotIn("Location", response.headers)

    def test_invalid_create_request_is_rejected_before_database_access(self):
        response = self.client.post("/api/users", json={"firstname": "Jamie"})

        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.json)

    def test_malformed_json_returns_json_error(self):
        response = self.client.post(
            "/api/users",
            data="{",
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.json)

    def test_api_wrong_method_returns_json_not_redirect(self):
        response = self.client.post("/api/users/1")

        self.assertEqual(response.status_code, 405)
        self.assertIn("error", response.json)
        self.assertNotIn("Location", response.headers)


if __name__ == "__main__":
    unittest.main()
