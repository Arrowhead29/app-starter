# App Starter

Makes new native iPhone apps for Kyle and ships them to TestFlight.

- `new_app.py` writes a complete app from `template/` into a new repo's folder.
- `.github/workflows/ship.yml` signs and uploads any of Kyle's native apps. The four signing secrets live in this repo only.
- `.github/workflows/check.yml` makes a sample app and compiles it whenever the template changes.

## Starting a new app

Kyle says something like "start a new app called TV Remote".

1. **Settle the name, color and one-line description.** Pick sensible ones from what he said rather than asking, and tell him what you picked.
2. **Have him make the repo.** Sessions can't create GitHub repos. Give him this link with the name filled in, and ask him to tap Create and change nothing else:

   `https://github.com/new?owner=Arrowhead29&visibility=public&name=tv-remote`

3. **Attach both repos** with push access (the new one and app-starter) and clone them side by side.
4. **Make the app:**

   ```
   cd app-starter
   python3 new_app.py "TV Remote" --out ../tv-remote --color teal --about "One remote for every TV in the house."
   ```

   It needs Pillow and numpy. `--category`, `--icon`, `--initials`, `--bundle` and `--module` are optional; run it with `--help`. Keep the `--out` folder named after the repo.
5. **Push it to main** and wait for the compile to pass.
6. **Run Ship:** `gh workflow run ship.yml -R Arrowhead29/app-starter --ref main -f repo=tv-remote`. The first run registers the bundle ID and stops. Then Kyle makes the app's record in App Store Connect, which only he can do. The steps are in the run's summary.
7. **Run Ship again** once he has. From then on, follow the new repo's own `CLAUDE.md`.

## Changing the starter

- When an app grows a piece that other apps would want, copy it back into `template/StarterApp/Kit/` and list it in `template/CLAUDE.md`.
- In the template, `StarterApp`, `app.starterapp.ios` and `Starter App` stand for the module, bundle ID and name. `new_app.py` swaps them, along with `{{REPO}}` and `{{ABOUT}}`.
- Ship runs with the signing keys in reach, so it only builds repos owned by this account. Keep it that way.
- Never ask Kyle for a secret's value in chat.
