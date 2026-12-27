# Mobile and Native

Security controls for Expo, React Native, desktop applications, and browser extensions.

## Secrets and Storage

- **Client Bundles Are Public**: Treat compiled mobile apps, desktop binaries, and browser extensions as reverse-engineerable by anyone. Never embed API keys with write or admin privileges, signing secrets, or service credentials in client code or `EXPO_PUBLIC_*` environment variables. Route privileged calls through a backend that authenticates the user.
- **Secure Token Storage**: Store session tokens, refresh tokens, and sensitive local keys in OS-backed secure storage (`expo-secure-store`, iOS Keychain, Android Keystore, or platform credential managers) rather than `AsyncStorage`, `localStorage`, plaintext preferences, or unencrypted SQLite files. Clear tokens on sign-out.
- **Local Data Minimization**: Avoid caching sensitive PII in unencrypted logs, crash reports, screenshots, app-switcher snapshots, or shared external storage.

## Links, WebViews, and IPC

- **Deep Links and Universal Links**: Treat every deep link, custom URL scheme, intent extra, and OAuth callback parameter as untrusted input. Validate hosts, paths, and schemes against an allowlist, use HTTPS Universal Links or App Links with verified domain association (`apple-app-site-association` / `assetlinks.json`), and require PKCE plus `state` verification on OAuth returns.
- **WebViews and Bridges**: Restrict WebViews to allowlisted `https:` origins, disable arbitrary file access (`allowFileAccess`, `allowUniversalAccessFromFileURLs`), block `javascript:` and untrusted custom schemes, and validate every message crossing a JS-to-native bridge before running native actions.
- **Desktop IPC and Extensions**: Keep local IPC servers bound to `127.0.0.1` with per-session authentication tokens and strict `Origin` checks. For browser extensions, request minimal host permissions, keep a strict manifest CSP, and avoid injecting unsanitized remote scripts or HTML into privileged pages.

## Transport and Build Integrity

- **TLS Hygiene**: Enforce HTTPS for all production traffic. Never ship disabled certificate validation, `NSAllowsArbitraryLoads`, or cleartext HTTP exceptions outside explicitly scoped local development builds.
- **Release and Update Integrity**: Keep release signing keys, App Store/Play Store credentials, and `EXPO_TOKEN` out of source control (managed in Infisical or CI secrets). Sign OTA updates and installers, and verify update integrity before applying them.
