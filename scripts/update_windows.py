"""Publish a verified Windows release to its own channel and refresh download links."""
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
FEED = ROOT / "updates/windows/latest.json"
README = ROOT / "README.md"
PUBLIC_KEY = ROOT / "scripts/windows-update.pub"
REPO = "losogudok/freemanvpn"
RELEASES = f"https://github.com/{REPO}/releases"
TAG = re.compile(r"windows-v(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}")
EXE = "FreemanVPN.exe"
ZIP = "FreemanVPN-win-x64.zip"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def version(entry):
    return tuple(map(int, entry["versionName"].split(".")))


def validate(release, raw, feed):
    tag = release["tag_name"]
    require(TAG.fullmatch(tag) and not release["draft"], "Expected a published Windows tag")
    channel = "preview" if release["prerelease"] else "stable"
    uploaded = {a["name"]: a for a in release["assets"] if a["state"] == "uploaded"}
    require(len(raw) <= 16384 and
            uploaded["windows.json"]["digest"] == "sha256:" + hashlib.sha256(raw).hexdigest(),
            "Invalid manifest size or digest")
    entry = json.loads(raw)
    require(set(entry) == {"versionName", "architecture", "releaseUrl", "assets", "signature"}
            and "windows-v" + entry["versionName"] == tag
            and all(n <= 65534 for n in version(entry))
            and entry["architecture"] == "x64" and entry["releaseUrl"] == f"{RELEASES}/tag/{tag}",
            "Unexpected Windows update metadata")
    assets = {a["name"]: a for a in entry["assets"]}
    require(len(entry["assets"]) == 2 and set(assets) == {EXE, ZIP}, "Expected EXE and ZIP")
    for name, asset in assets.items():
        remote = uploaded[name]
        require(set(asset) == {"name", "bytes", "sha256", "url"}
                and type(asset["bytes"]) is int and 0 < asset["bytes"] <= 512 * 1024 * 1024
                and asset["bytes"] == remote["size"]
                and asset["url"] == remote["browser_download_url"] == f"{RELEASES}/download/{tag}/{name}"
                and re.fullmatch("[0-9a-f]{64}", asset["sha256"])
                and remote["digest"] == "sha256:" + asset["sha256"], f"Invalid {name} asset")

    exe = assets[EXE]
    message = (f"FreemanVPN/windows/x64/v1\n{channel}\n{entry['versionName']}\n"
               f"{exe['bytes']}\n{exe['sha256']}\n").encode("ascii")
    with tempfile.TemporaryDirectory() as tmp:
        signature = Path(tmp) / "signature.der"
        signature.write_bytes(base64.b64decode(entry["signature"], validate=True))
        result = subprocess.run(["openssl", "dgst", "-sha256", "-verify", PUBLIC_KEY,
                                 "-signature", signature], input=message, capture_output=True)
        require(result.returncode == 0, "Invalid Windows update signature or channel")

    current = feed[channel]
    require(not current or version(entry) > version(current) or entry == current,
            "Refusing to replace or roll back a Windows build")
    return channel, entry


def update_links(index, old, new):
    # Prefer stable downloads when available, even after publishing a newer preview.
    old_tag, tag = ("windows-v" + (item["stable"] or item["preview"])["versionName"]
                    for item in (old, new))
    for section, suffix in (("download", "/"), ("tag", ")")):
        prefix = f"{RELEASES}/{section}/"
        require(prefix + old_tag + suffix in index,
                "Windows download links are out of sync")
        index = index.replace(prefix + old_tag + suffix, prefix + tag + suffix)
    return index


def promote(tag):
    require(TAG.fullmatch(tag), "Expected windows-vX.Y.Z")
    release = json.loads(subprocess.check_output(["gh", "api", f"repos/{REPO}/releases/tags/{tag}"]))
    require(release["tag_name"] == tag, "Unexpected release tag")
    raw = subprocess.check_output([
        "gh", "release", "download", tag, "-R", REPO, "-p", "windows.json", "-O", "-"])
    feed = json.loads(FEED.read_bytes())
    channel, entry = validate(release, raw, feed)
    updated = {**feed, channel: entry}
    index = update_links(README.read_text(encoding="utf-8"), feed, updated)
    README.write_text(index, encoding="utf-8")
    FEED.write_text(json.dumps(updated, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    promote(sys.argv[1])
