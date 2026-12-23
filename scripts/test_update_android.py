import hashlib
import json
import unittest

from update_android import REPO, SLOTS, validate


class AndroidFeedTest(unittest.TestCase):
    def setUp(self):
        tag = "android-v1.0.16"
        self.release = dict(tag_name=tag, prerelease=False, draft=False, assets=[])
        self.current = dict(baseVersionCode=15)
        self.manifest = dict(schemaVersion=1, baseVersionCode=16, minSupportedBaseVersionCode=1,
                             versionName="1.0.16", apks={})
        for abi, slot in SLOTS.items():
            name = f"app-direct-{abi}-release.apk"
            url = f"https://github.com/{REPO}/releases/download/{tag}/{name}"
            self.manifest["apks"][abi] = dict(versionCode=160 + slot, bytes=123, url=url, sha256="a"*64)
            self.release["assets"].append(dict(name=name, state="uploaded", size=123,
                                               browser_download_url=url, digest="sha256:" + "a"*64))

    def verify(self):
        raw = json.dumps(self.manifest).encode()
        digest = "sha256:" + hashlib.sha256(raw).hexdigest()
        self.release["assets"].append(dict(name="latest.json", state="uploaded", digest=digest))
        return validate(self.release, raw, self.current)

    def test_promote_and_replay(self):
        self.current = self.verify()
        self.assertEqual(self.current, self.verify())

    def test_no_downgrades(self):
        self.current["baseVersionCode"] = 17
        with self.assertRaises(ValueError):
            self.verify()

    def test_no_previews(self):
        self.release["prerelease"] = True
        with self.assertRaises(ValueError):
            self.verify()

    def test_no_replacement(self):
        self.current["baseVersionCode"] = 16
        with self.assertRaises(ValueError):
            self.verify()

    def test_bad_assets(self):
        for key, value in (("bytes", 124), ("url", "https://example.com/"),
                           ("sha256", "b"*64), ("versionCode", 152)):
            with self.subTest(key=key):
                apk = self.manifest["apks"]["arm64-v8a"]
                previous = apk[key]
                apk[key] = value
                with self.assertRaises(ValueError):
                    self.verify()
                apk[key] = previous

    def test_missing_abi(self):
        del self.manifest["apks"]["universal"]
        with self.assertRaises(ValueError):
            self.verify()


if __name__ == "__main__":
    unittest.main()
