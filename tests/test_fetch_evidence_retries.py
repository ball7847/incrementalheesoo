"""Original-file downloads are resilient but never bypass source SHA pin."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from unittest.mock import patch
from urllib.error import HTTPError, URLError

from tools.fetch_evidence import fetch


class EvidenceFetchRetriesTests(TestCase):
    def test_transient_connection_reset_retries_and_verifies_sha(self):
        original_bytes = b"original-pinned-source"
        entry = {"id": "tpt/test.js", "url": "https://example.test/test.js",
                 "sha256": sha256(original_bytes).hexdigest()}
        with TemporaryDirectory() as path:
            with patch("tools.fetch_evidence.urllib.request.urlopen", side_effect=[
                    URLError(ConnectionResetError(104, "Connection reset by peer")),
                    BytesIO(original_bytes)]) as request, patch(
                        "tools.fetch_evidence.time.sleep") as delay:
                fetch(entry, Path(path))
            self.assertEqual(request.call_count, 2)
            self.assertEqual(delay.call_count, 1)
            self.assertEqual((Path(path) / "tpt-live-test.js").read_bytes(),
                             original_bytes)

    def test_byte_mismatch_is_rejected_without_retry_or_writing(self):
        original = b"original-source"
        entry = {"id": "shark/file.js", "url": "https://example.test/file.js",
                 "sha256": sha256(original).hexdigest()}
        with TemporaryDirectory() as path:
            with patch("tools.fetch_evidence.urllib.request.urlopen",
                       return_value=BytesIO(b"tampered")) as request:
                with self.assertRaisesRegex(ValueError, "배포가 변경됨"):
                    fetch(entry, Path(path))
                self.assertEqual(request.call_count, 1)
            self.assertFalse((Path(path) / "shark-live-file.js").exists())

    def test_non_transient_http_404_must_fail_immediately(self):
        entry = {"id": "tpt/file.js", "url": "https://example.test/file.js",
                 "sha256": "0"*64}
        with TemporaryDirectory() as path:
            with patch("tools.fetch_evidence.urllib.request.urlopen",
                       side_effect=HTTPError(entry["url"], 404,
                                             "not found", {}, None)) as request:
                with self.assertRaises(HTTPError):
                    fetch(entry, Path(path))
            self.assertEqual(request.call_count, 1)

    def test_valid_existing_cache_does_not_download(self):
        original = b"source"
        entry = {"id": "shark/file.js", "url": "https://example.test/file.js",
                 "sha256": sha256(original).hexdigest()}
        with TemporaryDirectory() as path:
            (Path(path) / "shark-live-file.js").write_bytes(original)
            with patch("tools.fetch_evidence.urllib.request.urlopen") as request:
                fetch(entry, Path(path))
            request.assert_not_called()

    def test_persistent_transport_error_is_not_silenced(self):
        entry = {"id": "tpt/file.js", "url": "https://example.test/file.js",
                 "sha256": "0"*64}
        with TemporaryDirectory() as path:
            with patch("tools.fetch_evidence.urllib.request.urlopen",
                       side_effect=URLError("connection refused")) as request, patch(
                           "tools.fetch_evidence.time.sleep") as delay:
                with self.assertRaises(URLError):
                    fetch(entry, Path(path))
            self.assertEqual(request.call_count, 3)
            self.assertEqual(delay.call_count, 2)


if __name__ == "__main__":
    main()
