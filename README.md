# FreemanVPN

[Русский](#скачать) · [All releases](https://github.com/losogudok/freemanvpn/releases)

## Downloads

| Platform | Download | Notes |
| --- | --- | --- |
| Android | [ARM64 APK](https://github.com/losogudok/freemanvpn/releases/download/android-v1.0.16/app-direct-arm64-v8a-release.apk) · [Universal APK](https://github.com/losogudok/freemanvpn/releases/download/android-v1.0.16/app-direct-universal-release.apk) | Choose ARM64 for most phones or Universal if unsure. [All Android builds](https://github.com/losogudok/freemanvpn/releases?q=android-v) |
| Windows 10 and 11 · x64 | [Download ZIP](https://github.com/losogudok/freemanvpn/releases/download/windows-v0.1.6/FreemanVPN-win-x64.zip) · [Standalone EXE](https://github.com/losogudok/freemanvpn/releases/download/windows-v0.1.6/FreemanVPN.exe) | [Release notes](https://github.com/losogudok/freemanvpn/releases/tag/windows-v0.1.6) · No Windows publisher signature. Requires administrator access for the VPN adapter. |
| Linux | No public build yet | |
| iOS | No public build yet | |

The Windows ZIP includes the same executable, instructions and third-party licenses. Extract it before running FreemanVPN.exe. Check the SHA-256 digest against the checksum file on the release page.

**Windows updates** · If you have 0.1.3, exit FreemanVPN from the system tray and install the new EXE manually once. Starting with 0.1.4, the app checks on launch and every six hours. You can also use **Check for updates** in Settings or the tray menu. Disconnect the VPN and choose **Update and restart** to install. The app verifies the update signature and file hash.

## Скачать

- **Android** — [ARM64 для большинства смартфонов](https://github.com/losogudok/freemanvpn/releases/download/android-v1.0.16/app-direct-arm64-v8a-release.apk) или [универсальный APK](https://github.com/losogudok/freemanvpn/releases/download/android-v1.0.16/app-direct-universal-release.apk).
- **Windows 10 и 11, x64** — [архив с инструкцией](https://github.com/losogudok/freemanvpn/releases/download/windows-v0.1.6/FreemanVPN-win-x64.zip) или [отдельный EXE](https://github.com/losogudok/freemanvpn/releases/download/windows-v0.1.6/FreemanVPN.exe). [Описание выпуска](https://github.com/losogudok/freemanvpn/releases/tag/windows-v0.1.6). У приложения нет подписи издателя Windows. Для создания сетевого адаптера нужны права администратора. Перед запуском распакуйте архив.
- Для Linux и iOS публичных сборок пока нет.

**Обновления Windows** · Если у вас версия 0.1.3, закройте FreemanVPN через меню в трее и один раз замените EXE вручную. Начиная с версии 0.1.4 приложение проверяет обновления при запуске и каждые шесть часов. Проверить вручную можно в настройках или в трее через **Check for updates**. Отключите VPN и нажмите **Update and restart**. Перед установкой приложение проверяет подпись обновления и хеш файла.

## Release history

Each platform has its own version numbers and tags. Browse [Android](https://github.com/losogudok/freemanvpn/releases?q=android-v) or [Windows](https://github.com/losogudok/freemanvpn/releases?q=windows-v) releases. Use the platform links above for downloads. GitHub’s “Latest” label applies to the whole repository.

Direct Android installations check the [Android update feed](https://raw.githubusercontent.com/losogudok/freemanvpn/main/updates/android/latest.json). Versions through 1.0.15 use the [original Android repository](https://github.com/losogudok/freeman-vpn-public) to receive the migration update. Install it once to switch feeds. Google Play installations continue using Play.

The [Windows](updates/windows/latest.json) and [Linux](updates/linux/latest.json) indexes list stable releases separately from previews. An empty channel has no build available. GitHub’s automatic source archives contain release metadata and publishing tools only.
