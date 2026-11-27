"""HTTP tests for the patched local application.

Start the Flask application in a separate terminal before running:
python -m unittest discover -s tests -v
"""

import unittest

import requests

BASE_URL = "http://127.0.0.1:5000"
LOGIN_URL = f"{BASE_URL}/login"
COMMENTS_URL = f"{BASE_URL}/comments"


class PatchedSecurityTests(unittest.TestCase):
    def test_sql_injection_does_not_bypass_login(self):
        client = requests.Session()
        response = client.post(
            LOGIN_URL,
            data={
                "username": "' OR '1'='1' -- ",
                "password": "incorrect-password",
            },
            timeout=5,
            allow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("Вы вошли как:", response.text)

    def test_stored_xss_is_escaped(self):
        payload = "<script>alert('security-test')</script>"
        response = requests.post(
            COMMENTS_URL,
            data={"content": payload},
            timeout=5,
            allow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertNotIn(payload, response.text)
        self.assertIn("&lt;script&gt;", response.text)


if __name__ == "__main__":
    unittest.main()
