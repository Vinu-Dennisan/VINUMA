# Vinuma Android in-app updates

## Goal

Give Android users an in-app update notice. Vinuma checks a private update feed, shows a clear "Update available" message, and lets the user tap **Download & install**. Android still displays its own approval UI; Vinuma must never try to bypass Android's install permission or user confirmation.

## Important release/signing rule

The current Android workflow builds **debug APKs**. Do not treat those as a stable update channel. Debug signing keys created on temporary GitHub runners are not a reliable signing identity across builds. An APK can update an existing installation only when the new APK has the same Android application ID and is signed with the same certificate.

Before distributing an update-capable build:
1. Create one permanent release keystore.
2. Store the keystore and passwords only as GitHub Actions secrets (never commit them or put them in the APK).
3. Use the same keystore for every future release.
4. Increase Android `versionCode` for every release.
5. Keep the application ID stable: `com.vinuma.desktop`.
6. Back up the keystore securely; losing it can prevent updates to installed copies.

**Migration warning:** A debug APK already installed from a temporary CI runner may not accept a future release-signed APK as an in-place update. Users may need to uninstall that debug build first, which can remove local app data. We should make the first stable signed APK the recommended install before promising seamless updates.

## Signed release workflow (prepared)

A dedicated GitHub Actions workflow now exists at `.github/workflows/android-release.yml`. It builds an arm64 release APK, verifies its signature, and uploads it as a private-workflow artifact. It requires these repository Actions secrets:

- `ANDROID_KEY_BASE64`: the permanent JKS keystore encoded as one base64 string.
- `ANDROID_KEY_ALIAS`: the alias chosen when creating the keystore.
- `ANDROID_KEY_PASSWORD`: the keystore/key password (the workflow uses the same password for both, matching the documented Tauri setup).

The workflow strips whitespace from the Base64 secret before decoding it and verifies the decoded JKS with `keytool`. If decoding still fails, the secret content itself must be recreated from the original JKS; do not paste the secret into chat. The release workflow now runs on pushes to both the feature branch and `vinuma-desktop-cross-platform`, and derives version/versionCode metadata from `src-tauri/tauri.conf.json`.

If the user does not have Java locally, run the manual **Prepare Vinuma Android signing key** workflow at `.github/workflows/android-signing-setup.yml`. It generates a keystore on the GitHub-hosted runner and uploads a one-day private workflow artifact named `vinuma-android-signing-setup` containing the JKS file and its generated password. Download it promptly from the workflow run's Artifacts section. Treat the ZIP and its credentials file as highly sensitive: anyone with repository Actions artifact access may be able to retrieve them during the retention window. Store the JKS securely and save the password in a password manager, then delete the artifact/run if practical after setup.

On Windows PowerShell, from the folder containing `vinuma-release.jks`, create the base64 value and copy it to the clipboard with:
```powershell
[Convert]::ToBase64String([IO.File]::ReadAllBytes(".\\vinuma-release.jks")) | Set-Clipboard
```
Then add repository Actions secrets under **Settings → Secrets and variables → Actions**:
- `ANDROID_KEY_BASE64`: paste the clipboard value.
- `ANDROID_KEY_ALIAS`: `vinuma`.
- `ANDROID_KEY_PASSWORD`: the password in the downloaded credentials file.

Never paste the password or base64 keystore into chat, commit them, or print them in workflow logs. Keep a secure backup of the JKS and password. The signed release workflow has not yet completed successfully. A recent run passed the secret-presence check, cloud tests, frontend checks and Android project initialization, but failed while decoding `ANDROID_KEY_BASE64`.

## Proposed architecture

### 1. Private update feed

Add authenticated cloud API endpoints:
- `GET /api/app-updates/android/stable` returns the latest version metadata.
- `GET /api/app-updates/android/stable/apk` streams the APK only after validating the existing Vinuma bearer token.

The metadata should include:
- semantic version and Android `versionCode`
- release notes
- minimum supported version
- APK byte size
- SHA-256 digest

Do not put a GitHub personal access token or other long-lived secret in the Android app. The cloud service may access private release assets using a server-side secret, or store the release artifact in private object storage and stream it after authentication.

### 2. Android native installer

The Android side must:
- check the update feed periodically when the app opens (and provide a manual Check for updates action);
- compare Android `versionCode`, not just a display string;
- download to app-private cache over HTTPS with the user's authenticated session;
- verify the downloaded APK's SHA-256 digest before offering installation;
- use Android's supported package-install flow;
- explain and request Android's **Allow from this source** permission only when needed;
- let Android show the final install confirmation;
- handle cancellation, network failure, insufficient storage, and permission denial without breaking the current app.

The standard Tauri desktop updater is not an Android APK installer. Use a small Android-native Tauri plugin/bridge for the Android download and PackageInstaller flow. Keep desktop updater behavior separate.

### 3. User experience

- Settings: **Check for updates**
- When a newer version exists: show version, release notes, and **Download & install**.
- Show download progress and verification status.
- If current: show **Vinuma is up to date**.
- If install permission is disabled: explain the Android Settings step; never silently change it.

## Release and validation checklist

- [ ] Permanent release keystore generated and backed up securely.
- [ ] GitHub Actions release signing uses repository secrets; no secret values logged.
- [ ] Release workflow produces a signed APK and records SHA-256.
- [ ] Version code increases on every release.
- [ ] Private metadata and APK endpoints require authentication.
- [ ] Android native bridge verifies SHA-256 before installation.
- [ ] Test update from one signed version to a newer signed version.
- [ ] Test wrong hash, expired/invalid token, interrupted download, denied install permission, and cancelled install.
- [ ] Confirm app data survives a normal in-place update.
- [ ] Confirm debug builds are clearly marked as test-only.

## Current status

Partially prepared. The signing workflow and release metadata packaging are present, and the stable Android application ID is `com.vinuma.desktop`. The latest observed release run failed at keystore Base64 decoding; the workflow has since been hardened to strip whitespace and validate the JKS, but that fix still needs a successful rerun. The project still does not contain the private update endpoints, Android installer bridge, or in-app update UI. Do not describe automatic Android updates as available until implementation and device tests are complete.
