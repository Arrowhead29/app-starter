# App Starter

Start a new iPhone app and get it onto TestFlight without a Mac. In a Claude chat, say "start a new app called …".

## One-time setup

Add these four under *Settings → Secrets and variables → Actions → New repository secret*. They're the same values HeadlessVNC uses. No other app repo needs them.

| Secret | Value |
|---|---|
| `APP_STORE_CONNECT_ISSUER_ID` | Issuer ID |
| `APP_STORE_CONNECT_KEY_IDENTIFIER` | Key ID |
| `APP_STORE_CONNECT_PRIVATE_KEY` | everything in the `.p8` file |
| `CERTIFICATE_PRIVATE_KEY` | everything in the signing key file (the one without `.pub`) |

## For each new app

1. Make an empty public repo. Claude gives you a link with the name filled in.
2. Make the app's record in App Store Connect when Claude says its bundle ID is ready.

Claude does the rest.
