"""Promote a published Android release to the stable feed and download index."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

REPO = "losogudok/freemanvpn"
ROOT = Path(__file__).resolve().parents[1]
FEED = ROOT / "updates/android/latest.json"
README = ROOT / "README.md"
SLOTS = {"universal": 0, "armeabi-v7a": 1, "arm64-v8a": 2, "x86_64": 3}
TAG = re.compile(r"android-v[0-9]+\.[0-9]+\.[0-9]+")


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def validate(release, raw, current):
    tag = release["tag_name"]
    require(TAG.fullmatch(tag) and not release["draft"] and not release["prerelease"],
            "Expected a published stable Android release")
    assets = {asset["name"]: asset for asset in release["assets"] if asset["state"] == "uploaded"}
    require(len(raw) <= 256 * 1024 and
            assets["latest.json"]["digest"] == "sha256:" + hashlib.sha256(raw).hexdigest(),
            "Invalid manifest size or digest")
    manifest = json.loads(raw)
    require(manifest["schemaVersion"] == 1 and tag == "android-v" + manifest["versionName"],
            "Android manifest version mismatch")
    base = manifest["baseVersionCode"]
    minimum = manifest["minSupportedBaseVersionCode"]
    require(type(base) is int and type(minimum) is int and 1 <= minimum <= base <= 209999999,
            "Invalid Android base versions")
    require(base > current["baseVersionCode"] or manifest == current,
            "Refusing to replace or roll back an Android build")
    require(set(manifest["apks"]) == set(SLOTS), "Expected all four Android ABIs")
    for abi, slot in SLOTS.items():
        name = f"app-direct-{abi}-release.apk"
        apk = manifest["apks"][abi]
        asset = assets[name]
        url = f"https://github.com/{REPO}/releases/download/{tag}/{name}"
        require(type(apk["versionCode"]) is int and apk["versionCode"] == base * 10 + slot
                and apk["url"] == asset["browser_download_url"] == url
                and type(apk["bytes"]) is int and apk["bytes"] == asset["size"]
                and 0 < apk["bytes"] <= 150 * 1024 * 1024
                and re.fullmatch("[0-9a-f]{64}", apk["sha256"])
                and asset["digest"] == "sha256:" + apk["sha256"], f"Invalid {abi} asset")
    return manifest


def promote(tag):
    require(TAG.fullmatch(tag), "Expected android-vX.Y.Z")
    release = json.loads(subprocess.check_output([
        "gh", "api", f"repos/{REPO}/releases/tags/{tag}"]))
    require(release["tag_name"] == tag, "Unexpected release tag")
    raw = subprocess.check_output([
        "gh", "release", "download", tag, "-R", REPO, "-p", "latest.json", "-O", "-"])
    current = json.loads(FEED.read_bytes())
    validate(release, raw, current)
    old = "android-v" + current["versionName"]
    index = README.read_text(encoding="utf-8")
    prefix = f"https://github.com/{REPO}/releases/download/"
    require(prefix + old + "/" in index, "Android index is out of sync")
    README.write_text(index.replace(prefix + old + "/", prefix + tag + "/"), encoding="utf-8")
    FEED.write_bytes(raw)


if __name__ == "__main__":
    promote(sys.argv[1])
