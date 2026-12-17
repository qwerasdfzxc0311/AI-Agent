import tempfile, unittest, subprocess
from unittest.mock import patch
from agent.runtime.browser import BrowserRunner

class BrowserRunnerTests(unittest.TestCase):
    def test_rejects_private_url_before_docker(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(Exception):
                BrowserRunner(tmp).open("http://127.0.0.1/admin")
    def test_requires_browser_image(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch("agent.runtime.browser.subprocess.run",return_value=subprocess.CompletedProcess([],1,"","")):
                with self.assertRaises(RuntimeError):
                    BrowserRunner(tmp).open("https://example.com")
if __name__=="__main__": unittest.main()
