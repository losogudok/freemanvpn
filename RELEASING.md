# Publishing FreemanVPN

Use one GitHub release per platform and version. Keep application source, signing keys, build logs and test media in the platform projects. Upload distributable files as GitHub release assets.

| Platform | Tag format | Distribution |
| --- | --- | --- |
| Android | `android-vX.Y.Z` | Signed APKs and SHA256SUMS |
| Windows | `windows-vX.Y.Z` | x64 ZIP, standalone EXE and their SHA-256 files |
| Linux | `linux-vX.Y.Z` | Packages by architecture with checksums |
| iOS | `ios-vX.Y.Z` | Release notes with the official distribution link |

Use a new version for a changed binary. Use GitHub's prerelease flag for previews. Link to a specific tag or platform feed from the download index. A repository-wide latest link can resolve to a different platform.

## Android

Continue publishing signed builds to [the Android feed](https://github.com/losogudok/freeman-vpn-public). Installed clients use its `releases/latest/download/latest.json` URL. Keep that repo Android-only.

[Mirror signed Android releases](https://github.com/losogudok/freemanvpn/actions/workflows/mirror-android.yml) checks every six hours and can also run manually on main. It copies missing stable releases from 1.0.15 onward. It matches the version, URL, size and SHA-256 of all four APKs to the original manifest, then publishes them unchanged. Older versions stay in the Android archive. The download index links directly to the feed so updates are available before the next mirror run.

If an upload is interrupted, inspect the draft and verify all assets before publishing. The mirror skips published versions and stops on unfinished drafts.

## Windows

From the Windows project, build the release, run the tests and verify the packaged files. Prepare public notes with supported Windows versions, signing status, changes and known issues. For a preview, set the version and notes path and run the following in a shell with GitHub CLI access.

```sh
set -eu
: "${VERSION:?Set VERSION to X.Y.Z}"
: "${NOTES:?Set NOTES to the release notes path}"
(cd dist && sha256sum -c FreemanVPN.exe.sha256 FreemanVPN-win-x64.zip.sha256)
gh release create "windows-v$VERSION" --repo losogudok/freemanvpn \
  --prerelease --latest=false --title "FreemanVPN for Windows $VERSION" \
  --notes-file "$NOTES" dist/FreemanVPN.exe dist/FreemanVPN-win-x64.zip \
  dist/FreemanVPN.exe.sha256 dist/FreemanVPN-win-x64.zip.sha256
```

For stable releases omit `--prerelease`. Verify public downloads and update both language sections of the download index when changing the recommended version.
