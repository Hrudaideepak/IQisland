# IQIsland

A survival-puzzle game built with Python and Kivy. Stranded on a mysterious
island, you keep your **hunger**, **energy** and **sanity** above zero by
exploring the island map and solving logic, memory, spatial and word puzzles.

## Project layout

```
main.py                  App entry point (Kivy)
core/                    Game logic: stats, event bus, game loop, inventory,
                         settings, save system, constants
puzzles/                 Puzzle types, factory, loader
island/                  Island map graph, map nodes, weather system
ui/                      Kivy screens, widgets, adaptive audio
networking/              Firebase auth/db/rest + Play Billing facade
utils/                   Logging, math, JSON helpers, crash reporting
data/                    Game data (puzzles, items, locations, dialogues)
assets/                  Generated images, fonts and sounds
tools/                   Asset generation script (reproducible builds)
tests/                   Pytest suite (UI smoke tests need a display)
.github/workflows/       CI: tests + backend build + APK build
firebase_backend/        Cloud Functions (TypeScript) + Firestore rules
```

## Running the game (desktop dev)

```bash
pip install -r requirements.txt
python main.py
```

## Running the tests

```bash
python -m pytest tests/           # core + logic (headless-safe)
xvfb-run -a python -m pytest tests/   # everything incl. UI smoke tests
```

## Building the Android APK

```bash
pip install buildozer cython
buildozer -v android debug        # -> bin/iqisland-0.2.0-arm64-v8a-debug.apk
```

The repo-validated `buildozer.spec` pins `kivy==2.3.1`, API 34, min SDK 23,
portrait orientation, arm64-v8a/armeabi-v7a, and the generated app icon.
First build downloads the Android SDK/NDK (several GB); after that it's
incremental.

**Release signing** — generate a keystore once, keep it out of git:

```bash
keytool -genkey -v -keystore release.keystore -alias iqisland \
    -keyalg RSA -keysize 2048 -validity 10000
```

CI (`.github/workflows/build-apk.yml`) builds a signed release AAB when these
repo secrets are set: `BUILDOZER_RELEASE_KEYSTORE_B64` (base64 of the
keystore), `BUILDOZER_RELEASE_KEYSTORE_PASSWD`,
`BUILDOZER_RELEASE_KEYALIAS_PASSWD`.

## Backend

```bash
cd firebase_backend/functions
npm ci
npm run build   # type-check + compile
npm test        # solution-checker unit tests
```

`verifySolution` validates auth, checks the answer against the Firestore
`puzzles` collection, and grants rewards idempotently via a transaction.
Firestore rules: users/islands readable+writable only by their owner;
puzzles read-only for signed-in users.

## Play Store checklist

- [x] buildozer.spec pinned & validated
- [x] App icon (generated logo)
- [x] Signed release AAB via CI
- [x] Crash log handler (writes to user data dir)
- [x] Privacy policy (PRIVACY_POLICY.md — host publicly, fill in contact)
- [x] Firestore rules denying default access
- [x] Server-side solution verification (no client-trust)
- [ ] Screenshots & Play listing copy
- [ ] Content rating (IARC questionnaire)
- [ ] Data-safety form (anonymous UID only — see PRIVACY_POLICY.md)
- [ ] Internal-testing track rollout
