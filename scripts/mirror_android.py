"""Mirror stable Android APKs without changing the app's original update feed."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile

SOURCE = "losogudok/freeman-vpn-public"
HUB = "losogudok/freemanvpn"
FIRST_VERSION = (1, 0, 15)
ABIS = ("arm64-v8a", "armeabi-v7a", "x86_64", "universal")


def releases(repo):
    output = subprocess.check_output([
        "gh", "api", f"repos/{repo}/releases?per_page=100", "--paginate", "--slurp",
    ])
    return [release for page in json.loads(output) for release in page]


def verify(directory, tag):
    manifest = json.loads((directory / "latest.json").read_bytes())
    if manifest["schemaVersion"] != 1 or manifest["versionName"] != tag[1:]:
        raise ValueError(f"Android manifest does not match {tag}")
    checksums = []
    for abi in ABIS:
        apk = directory / f"app-direct-{abi}-release.apk"
        expected = manifest["apks"][abi]
        url = f"https://github.com/{SOURCE}/releases/download/{tag}/{apk.name}"
        with apk.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        if (expected["url"] != url or expected["bytes"] != apk.stat().st_size
                or expected["sha256"] != digest):
            raise ValueError(f"Android manifest mismatch for {apk.name}")
        checksums.append(f"{digest}  {apk.name}\n")
    (directory / "SHA256SUMS").write_text("".join(checksums), encoding="ascii")


def mirror(tag):
    with tempfile.TemporaryDirectory() as temp:
        directory = Path(temp)
        names = [f"app-direct-{abi}-release.apk" for abi in ABIS]
        patterns = [f"--pattern={name}" for name in names + ["latest.json"]]
        subprocess.run(["gh", "release", "download", tag, "-R", SOURCE, "-D", temp,
                        *patterns], check=True)
        verify(directory, tag)
        notes = (f"[Original release and changelog](https://github.com/{SOURCE}/releases/tag/{tag})\n\n"
                 "Choose **arm64-v8a** for most phones or **universal** if unsure. "
                 "The signed APKs are byte-for-byte copies verified against the Android update manifest.\n\n"
                 "Для большинства смартфонов подходит **arm64-v8a**. "
                 "Если вы не уверены, скачайте **universal**.")
        subprocess.run(["gh", "release", "create", f"android-{tag}", "-R", HUB,
                        "--title", f"FreemanVPN for Android {tag[1:]}", "--notes", notes,
                        *(directory / name for name in names), directory / "SHA256SUMS"], check=True)


def main():
    existing = {r["tag_name"]: r for r in releases(HUB)}
    candidates = {}
    for release in releases(SOURCE):
        tag = release["tag_name"]
        if release["draft"] or release["prerelease"] or not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", tag):
            continue
        version = tuple(map(int, tag[1:].split(".")))
        if version >= FIRST_VERSION:
            candidates[version] = tag
    for _, tag in sorted(candidates.items()):
        current = existing.get(f"android-{tag}")
        if current is None:
            mirror(tag)
        elif current["draft"] or current["prerelease"]:
            raise RuntimeError(f"Check unfinished Android release for {tag}")


if __name__ == "__main__":
    main()
