# Publishing FreemanVPN

Use one GitHub release per platform and version. Keep application source, signing keys, build logs and test media in the platform projects. Upload distributable files as GitHub release assets.

| Platform | Tag format | Distribution |
| --- | --- | --- |
| Android | `android-vX.Y.Z` | Signed APKs, latest.json and SHA256SUMS |
| Windows | `windows-vX.Y.Z` | x64 ZIP, standalone EXE, checksums and signed windows.json |
| Linux | `linux-vX.Y.Z` | Packages by architecture with checksums |
| iOS | `ios-vX.Y.Z` | Release notes with the official distribution link |

Use a new version for a changed binary. Use GitHub's prerelease flag for previews. Link to a specific tag or platform feed from the download index. A repository-wide latest link can resolve to a different platform.

## Android

Use the direct APK workflow in the Android project with a new version name and increasing base version code. The workflow derives the platform tag, verifies the signed APKs and publishes them here using a token with Contents write access to this repository. A failed publishing step retains the verified files in a private workflow artifact for seven days.

[Update Android feed](https://github.com/losogudok/freemanvpn/actions/workflows/android-feed.yml) processes stable Android releases. It compares all four ABI entries in the attached manifest with GitHub’s asset URLs, byte counts and SHA-256 digests. It verifies the version codes and commits the manifest and download links together. It rejects downgrades and replacements. To retry, run the workflow on main with the existing Android tag.

The direct app checks [updates/android/latest.json](https://raw.githubusercontent.com/losogudok/freemanvpn/main/updates/android/latest.json). GitHub may cache the raw file briefly. Check both this URL and the actual APK links after promotion. Previews never advance this feed.

Android 1.0.16 is the last release for the [original repository](https://github.com/losogudok/freeman-vpn-public). Preserve its latest.json and APKs for older installations. All subsequent releases go here only.

## Linux

Update `updates/linux/latest.json` with the published asset sizes, SHA-256 hashes and versioned URLs when shipping Linux builds. Keep test builds in `preview`. A null channel means no release. These files are download metadata and do not install updates.

## Windows

From the Windows project, test the app and run `python3 scripts/package.py --sign-update` on the signing machine. Keep the private key offline between releases. Match the app channel to the GitHub prerelease flag. Prepare public notes with supported Windows versions, signing status, changes and known issues. For a preview, set the version and notes path and run the following in a shell with GitHub CLI access.

```sh
set -eu
: "${VERSION:?Set VERSION to X.Y.Z}"
: "${NOTES:?Set NOTES to the release notes path}"
(cd dist && sha256sum -c FreemanVPN.exe.sha256 FreemanVPN-win-x64.zip.sha256)
gh release create "windows-v$VERSION" --repo losogudok/freemanvpn \
  --prerelease --latest=false --title "FreemanVPN for Windows $VERSION" \
  --notes-file "$NOTES" dist/FreemanVPN.exe dist/FreemanVPN-win-x64.zip \
  dist/FreemanVPN.exe.sha256 dist/FreemanVPN-win-x64.zip.sha256 dist/windows.json
```

For stable releases, build with the stable channel, use a fresh version and omit `--prerelease`. Publish with an account that can trigger release workflows.

[Update Windows feed](https://github.com/losogudok/freemanvpn/actions/workflows/windows-feed.yml) checks the version, architecture, expected URLs, sizes and GitHub asset digests. It verifies the ECDSA signature over the channel, version, EXE size and SHA-256 using the public key in `scripts/windows-update.pub`. Only the matching channel in [the Windows feed](updates/windows/latest.json) advances. The download links prefer stable when available. To retry, run the workflow on main with the original tag. Check the [raw feed](https://raw.githubusercontent.com/losogudok/freemanvpn/main/updates/windows/latest.json) and download links after publishing.

Windows preview builds accept newer previews or stable builds. Stable builds only accept newer stable releases. The update signature is separate from Windows Authenticode. Document the Windows publisher status in each release.
