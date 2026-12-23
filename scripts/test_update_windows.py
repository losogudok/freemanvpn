import base64
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import update_windows as windows


class WindowsFeedTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        private = Path(temp.name) / "key"
        public = Path(temp.name) / "public"
        subprocess.run(["openssl", "genpkey", "-algorithm", "EC", "-pkeyopt",
                        "ec_paramgen_curve:P-256", "-out", private], check=True)
        subprocess.run(["openssl", "pkey", "-in", private, "-pubout", "-out", public], check=True)
        key = patch.object(windows, "PUBLIC_KEY", public)
        key.start()
        self.addCleanup(key.stop)
        self.feed = dict(stable=None, preview=dict(versionName="0.1.9"))
        tag = "windows-v0.1.10"
        self.release = dict(tag_name=tag, prerelease=True, draft=False, assets=[])
        message = ("FreemanVPN/windows/x64/v1\npreview\n0.1.10\n123\n" + "a"*64 + "\n").encode()
        sig = subprocess.check_output(["openssl", "dgst", "-sha256", "-sign", private], input=message)
        self.entry = dict(versionName="0.1.10", architecture="x64", assets=[],
                          releaseUrl=f"{windows.RELEASES}/tag/{tag}",
                          signature=base64.b64encode(sig).decode())
        for name in (windows.EXE, windows.ZIP):
            url = f"{windows.RELEASES}/download/{tag}/{name}"
            self.entry["assets"].append(dict(name=name, bytes=123, url=url, sha256="a"*64))
            self.release["assets"].append(dict(name=name, state="uploaded", size=123,
                                               browser_download_url=url, digest="sha256:" + "a"*64))

    def verify(self):
        raw = json.dumps(self.entry).encode()
        self.release["assets"].append(dict(name="windows.json", state="uploaded",
                                           digest="sha256:" + hashlib.sha256(raw).hexdigest()))
        return windows.validate(self.release, raw, self.feed)

    def test_promote_and_replay(self):
        channel, entry = self.verify()
        self.assertEqual(channel, "preview")
        self.feed[channel] = entry
        self.assertEqual((channel, entry), self.verify())

    def test_reject_replacement_and_rollback(self):
        for v in ("0.1.10", "0.2.0"):
            self.feed["preview"]["versionName"] = v
            with self.assertRaisesRegex(ValueError, "replace"):
                self.verify()

    def test_reject_channel_change(self):
        self.release["prerelease"] = False
        with self.assertRaisesRegex(ValueError, "signature"):
            self.verify()

    def test_reject_modified_executable_even_if_github_digest_matches(self):
        self.entry["assets"][0]["sha256"] = "b"*64
        self.release["assets"][0]["digest"] = "sha256:" + "b"*64
        with self.assertRaisesRegex(ValueError, "signature"):
            self.verify()

    def test_reject_zip_mismatch(self):
        self.release["assets"][1]["size"] += 1
        with self.assertRaisesRegex(ValueError, "zip"):
            self.verify()

    def test_download_links_prefer_stable(self):
        index = (f"({windows.RELEASES}/tag/windows-v0.1.9) "
                 f"({windows.RELEASES}/download/windows-v0.1.9/FreemanVPN.exe)")
        stable = dict(stable=dict(versionName="1.0.0"), preview=self.entry)
        updated = windows.update_links(index, self.feed, stable)
        self.assertEqual(updated, index.replace("0.1.9", "1.0.0"))
        self.assertEqual(updated, windows.update_links(updated, stable,
                         dict(stable=stable["stable"], preview=dict(versionName="1.1.0"))))
