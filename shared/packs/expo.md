# Expo / React Native pack

- **Bundle secrets:** everything in `EXPO_PUBLIC_*`, `app.json`/`app.config.*` `extra`, and JS
  constants ships inside the app and can be extracted. No service-role keys, payment secrets, admin
  tokens or third-party secret API keys (OpenAI, Twilio, Stripe secret). Proxy such calls through
  your backend.
- **Token storage:** session/refresh tokens in `expo-secure-store` (Keychain/Keystore), not
  `AsyncStorage` or MMKV without encryption.
- **Trusting the client:** the API must re-check role, price, user id and entitlements sent by the
  app; client-side checks (hidden screens, `isAdmin` flags) are not security.
- **Deep links / universal links:** routes that perform actions from link params (password reset,
  payment confirm, OAuth callback) must validate state/tokens; custom schemes can be claimed by other
  apps (prefer verified universal/app links for auth callbacks).
- **OAuth:** PKCE with `expo-auth-session`; redirect URIs allowlisted on the provider.
- **OTA updates (EAS Update):** channels/branches per environment; code signing enabled for updates
  if available on the plan; a rollback path.
- **Network:** no `http://` endpoints in production config; Android `usesCleartextTraffic` false;
  certificate pinning (note as defence in depth).
- **WebViews:** `originWhitelist={['*']}` with `javaScriptEnabled` and `onMessage` bridges that run
  native actions = high risk; validate message origin.
- **Logging/analytics:** no tokens, PII or health data in `console.log`, Sentry breadcrumbs or
  analytics events.
- **Payments:** in-app digital goods must follow store rules (IAP); physical goods via Stripe SDK
  with server-side PaymentIntents (see the Stripe pack).
