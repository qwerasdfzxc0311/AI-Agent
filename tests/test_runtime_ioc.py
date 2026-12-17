import unittest
from agent.runtime.ioc import IOCExtractor


class IOCExtractorTests(unittest.TestCase):
    def test_extracts_defanged_indicators(self):
        text = "hxxps://bad[.]example and 8.8.8.8 " + "a" * 64
        rows = IOCExtractor().extract(text)
        pairs = {(row["kind"], row["value"]) for row in rows}
        self.assertIn(("domain", "bad.example"), pairs)
        self.assertIn(("ipv4", "8.8.8.8"), pairs)
        self.assertIn(("sha256", "a" * 64), pairs)

    def test_ignores_private_ip(self):
        rows = IOCExtractor().extract("192.168.1.1 10.0.0.2")
        self.assertFalse(any(row["kind"] == "ipv4" for row in rows))


if __name__ == "__main__":
    unittest.main()
