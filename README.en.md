[한국어](README.md) · **English**

# Carplay_Hud_Custom — CarPlay HUD advanced settings, MINI custom

Makes the releases behind the MINI Custom App Installer's **CarPlay HUD tab → 'MINI custom'** (split out of the installer repo on 2026-12-16).
It builds st1ng / bugfinderx nbtevo-carplay-advanced 1.6.x source with the MINI patch chain.
For the Wide View picture use [Carplay-Hud-Wide-View](https://github.com/shinjy0720/Carplay-Hud-Wide-View) instead.

| Path | Contents |
|---|---|
| `patch/` | MINI patch chain (hud_*.py, mini_menu.py, ko_texts.py, menu_location.py, ko_aa_texts.py …) |
| `upstream/` | Upstream source zip (nbtevo-carplay-advanced-1.6.x) |
| `release-notes/` | Release notes (`v<version>.md`) |
| `.github/workflows/build-hud-release.yml` | Build and release (manual run, version as input) → tag `v<version>`, `mini-hud-payload-V<version>.zip` |
| `.github/workflows/release-notes.yml` | Re-applies release notes |

## How it is built
The workflow **checks out MINI-Custom-App-Installer as the base** (shared tools: tools/qa, usb, adas camera DB, art_pf, hudfont, third_party),
lays this repo's `patch/`, `upstream/` and `release-notes/` and **AA_HUD_CUSTOM's `tools/nbt-aahud`** (shared HUD defaults `aahud-defaults`) on top,
and builds from the same paths as before.

## Used by
- **AA_HUD_CUSTOM** (AA HUD advanced settings, MINI custom): draws with the same patch chain (`apply-hud-patches.sh` reads this repo's build-hud-release.yml)
- MINI-Custom-App-Installer's EntryNav2 HUD (en2hud), the repack workflows, CarPlay HUD Wide View 0.1.x, EntryNav2 Wide View
- Rule: CP (this repo) and AA (AA_HUD_CUSTOM) are changed and released together.

Plugin licence: PolyForm Noncommercial 1.0.0 (not for sale).
