import unittest
from unittest.mock import Mock, patch

from app import get_data


class GetDataTests(unittest.TestCase):
    @patch("app.requests.get")
    def test_get_data_returns_api_response(self, mock_get):
        response = Mock()
        response.json.return_value = {"service": "serviceB", "status": "ok"}
        mock_get.return_value = response

        result = get_data()

        self.assertEqual(result, {"service": "serviceB", "status": "ok"})
        mock_get.assert_called_once_with("https://api.github.com")


if __name__ == "__main__":
    unittest.main()
