import unittest
from unittest.mock import patch, MagicMock
from stocklab.notify import send_alert_webhook

class NotifyTests(unittest.TestCase):
    def test_no_events_does_not_send(self):
        with patch("stocklab.notify.urlopen") as send:
            result=send_alert_webhook([], "https://example.invalid/hook")
        self.assertFalse(result["sent"])
        send.assert_not_called()
    def test_missing_webhook_is_safe(self):
        with patch.dict("os.environ", {}, clear=True):
            result=send_alert_webhook([{"symbol":"AAPL","condition":"above_or_at","level":200,"price":201}])
        self.assertEqual(result["reason"],"ALTMASH_NOTIFY_URL_not_configured")
    def test_rejects_non_https(self):
        with self.assertRaises(ValueError):
            send_alert_webhook([{"symbol":"AAPL","condition":"above_or_at","level":200,"price":201}],"http://example.com")
    def test_posts_to_user_webhook(self):
        response=MagicMock();response.status=200;response.__enter__.return_value=response;response.__exit__.return_value=False
        with patch("stocklab.notify.urlopen",return_value=response) as send:
            result=send_alert_webhook([{"symbol":"AAPL","condition":"above_or_at","level":200,"price":201}],"https://example.com/hook")
        self.assertTrue(result["sent"])
        self.assertEqual(result["event_count"],1)
        send.assert_called_once()

if __name__ == "__main__": unittest.main()
