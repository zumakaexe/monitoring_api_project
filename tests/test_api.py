import json
import unittest
from app import app, API_KEY


class MonitoringApiTestCase(unittest.TestCase):
    def setUp(self):
        # Create a test client
        self.client = app.test_client()
        self.headers = {
            "Content-Type": "application/json",
            "X-API-Key": API_KEY,
        }

    def test_health_endpoint(self):
        """Health endpoint should return status ok."""
        response = self.client.get("/api/v1/health")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data.get("status"), "ok")

    def test_metrics_unauthorized_without_api_key(self):
        """POST /metrics without API key should be unauthorized."""
        resp = self.client.post(
            "/api/v1/metrics",
            data=json.dumps({}),
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 401)

    def test_metrics_bad_request_missing_fields(self):
        """POST /metrics with missing fields should return 400."""
        payload = {
            "host": "test-host",
            "cpu_usage": 50.0,
            # mem_usage and disk_usage missing on purpose
        }
        resp = self.client.post(
            "/api/v1/metrics",
            data=json.dumps(payload),
            headers=self.headers,
        )
        self.assertEqual(resp.status_code, 400)
        data = resp.get_json()
        self.assertIn("missing", data)

    def test_metrics_ok(self):
        """POST /metrics with valid payload should return 201."""
        payload = {
            "host": "test-host",
            "cpu_usage": 42.5,
            "mem_usage": 70.0,
            "disk_usage": 80.1,
        }
        resp = self.client.post(
            "/api/v1/metrics",
            data=json.dumps(payload),
            headers=self.headers,
        )
        self.assertEqual(resp.status_code, 201)
        data = resp.get_json()
        self.assertEqual(data.get("status"), "stored")
        metric = data.get("metric", {})
        self.assertEqual(metric.get("host"), "test-host")


if __name__ == "__main__":
    unittest.main()
