# Crown of Dust v2 — تاج الغبار (0 A.D. R28 Arabic Mobile Edition)
## Full Audit, Fixes, Redesign & Handoff Specification

**Base Game:** 0 A.D. Release 28 "Boiorix" (Wildfire Games, GPL-2.0-or-later code / CC BY-SA 3.0 art & audio)  
**Base Android Port:** Unofficial ARM64 port `0.28.0-android.5` by `rfsoftware.it` (itch.io)  
**Baseline APK SHA-256:** `858e7a6e229f6cd547e9f4361dfb8760de870cf57f1d98d88d31d5460e961f18` (backed up as `crown-of-dust.orig.apk`)  
**Target Device:** POCO X7 Pro (Android 10+, ARM64, allow ~6 GB free storage to install)

---

## 1. Critical Bugs Found in the Baseline APK (Fixed in v2)

| # | Severity | Baseline Defect (Verified) | Fix Applied in v2 |
|---|---|---|---|
| 1 | **CRITICAL** | **Only 3 of 16 `ar.public-*.po` files** (`gui-gamesetup`, `gui-ingame`, `gui-other` = 2,597 / 6,819 = 38%) were actually packed inside `public.zip` (and `ar.public-gui-ingame.po`, `ar.public-gui-other.po`, and `ar.mod-selector.po` were older versions). **13 files (4,222 strings) were missing.** | Injected **all 16/16** `ar.public-*.po` files, latest `ar.mod-selector.po`, and `ar.engine.po`. |
| 2 | **CATASTROPHIC** | Bundled `FreeSans.ttf`, `FreeSansBold.ttf`, `FreeSansOblique.ttf`, and `LinBiolinum*.ttf` in `mod.zip` have **0/42 Arabic base glyphs** and miss **50/144** unique non-ASCII chars in the Arabic POs — UI text would render as tofu boxes `□□□`. No `[fonts.ar.sans]` block existed in `default.cfg`. | Bundled **`DejaVuSans.ttf`** and **`DejaVuSans-Bold.ttf`** (**0/144 missing chars**, 125/125 Presentation Forms B, 8/8 Lam-Alef ligatures) into `mod.zip/fonts/` and configured `[fonts.ar.sans]` + `[fonts.sans]` fallback in `default.cfg`. |
| 3 | **CRITICAL** | 0 A.D. R28 renders via FreeType direct glyph lookup without HarfBuzz/FriBidi/ICU Arabic shaping in `CTextRenderer` (`libpyrogenesis.so` contains zero `harfbuzz`, `fribidi`, `ubidi_`, or `u_shapeArabic` symbols). Raw logical Arabic renders disconnected and reversed. | Added deterministic `tools/shape_ar_for_0ad.py` converting Arabic into visual-order Presentation Forms B (preserving `%(name)s`, `[tags]`, LTR runs, numbers, line order, paired brackets). Pristine logical POs are preserved untouched in `l10n-ar/`. Verified visually using Pillow `Layout.BASIC` (no-HarfBuzz) simulation. |
| 4 | **CRITICAL** | **Stale `.xml.cached.xmb` files** remained inside `public.zip` (`TopPanel.xml.cached.xmb` still had `36px` height; `training_panel.xml.cached.xmb` still had `38×38` buttons), shadowing every touch overlay XML edit. | `build_crown_of_dust.py` automatically strips `*.xml.cached.xmb` for every overridden `.xml` inside `public.zip` and `mod.zip`. |
| 5 | **CRITICAL** | All **19 launcher strings** inside `resources.arsc` (`app_name`, `launcher_title`, `play`, `controls_message`, `about_message`, etc.) were in **Indonesian** (`"0 A.D."`, `"MULAI GAME"`, `"0,42 detik"`). | Replaced `resources.arsc` and `res/drawable/icon.png` via `aapt2` with complete Arabic **Crown of Dust — تاج الغبار** strings (accurate 0.38s long-press guide + attribution) and custom golden crown icon, verified with **21/21 identical resource IDs** (`0x7f010000`–`0x7f030000`). |
| 6 | **HIGH** | **6 HUD clipping/overlap bugs** in old `mod/crown-of-dust/` overlay: `ResearchProgress.xml` (38px wide vs 46px button, overlapped 44px `TopPanel` at `y=40`, slider `37px`), `alert_panel.xml` (40px tall, 118px wide vs 3×46px), `stance_panel.xml` (40px tall), `queue_panel.xml` (38px button vs 42px icon), `research_panel.xml` (off-center pair icon), `selection_group_icons.xml` (38px wide vs 46px button). | Fixed every container and inner icon size (`48px` `TopPanel`, `52px` wide side strips, `y=52` below top bar, `46×46` buttons with `3 3 43 43` icons, `150px` alert strip, centered research pair icon). |

---

## 2. Phase B / C / D / E Upgrades Added in v2

- **Phase B — Mobile-First UI Redesign (`mod/crown-of-dust/`):**
  - **Custom branding art:** Generated rounded app icon (`res/drawable/icon.png`), golden-hour Petra canyon desert city main menu background (`art/textures/ui/pregame/backgrounds/cod_background.png`), and circular Nabataean Arab faction emblem (`art/textures/ui/session/portraits/emblems/emblem_arab.png`).
  - **Main Menu:** Wider `320px` panel (`28 -2 348 100%+2`), larger thumb buttons (`ButtonHeight=36`, `Margin=5`, `MenuSpeed=1.6`, verified to fit 626px effective height at 720p `gui.scale=1.15`), Crown of Dust Arabic identity, clear Wildfire Games & `rfsoftware.it` credits, animated parallax background (`crown_of_dust.xml`).
  - **Game Setup:** Mobile-first default map size changed from Normal (256) to **Small (192 tiles)** in `simulation/data/settings/map_sizes.json`.
  - **In-Game HUD:** Fixed `TopPanel.xml` (`48px`), `MenuButton.xml` (`192×40`), `GameSpeedControl.xml` (`y=52`), `Menu.xml` (`220px` wide pause menu, `40px` tall buttons), and all 6 selection/queue/research panels.
  - **Loading Screen:** Added 12 Crown of Dust mobile touch & lore tips in `gui/text/quotes.txt` with 100% Arabic translation.
- **Phase C — Performance & Config (`assets/data/config/default.cfg`):**
  - Configured `[fonts.ar.sans]` (`DejaVuSans.ttf` / `DejaVuSans-Bold.ttf`) and `[fonts.sans]` fallback.
  - Mobile-balanced graphics defaults: `shadowquality = -1`, `shadowpcf = false`, `waterrealdepth = false`, `waterrefraction = false`, `waterreflection = false`, `vsync = true`.
  - Integrity manifest `assets/data-manifest.json` updated with exact new `size` and `sha256` for `mods/mod/mod.zip`, `mods/public/public.zip`, `config/default.cfg`, and `l10n/ar.engine.po`.
- **Phase D — Playable Arab Civilization (`arab` — العرب الأنباط):**
  - `simulation/data/civs/arab.json` (`SelectableInGameSetup: true`), `simulation/templates/special/players/arab.xml`, custom Nabataean emblem.
  - **32 structures**, **52 units**, **3 unique technologies** (`arab/incense_trade`, `arab/rock_cisterns`, `arab/desert_camelry`), **1 team bonus aura** (`teambonuses/arab_player_teambonus`: Traders +15% profit, +10% speed).
  - Historical Arab/Nabataean heroes: **Aretas IV (الحارث الرابع)**, **Obodas III (عبادة الثالث)**, **Malichus II (مالك الثاني)**, **Queen Shaqilat (الملكة شقيلة)**; Wonder: **Al-Khazneh — الخزنة (أعجوبة البتراء)**; Camel archer visual using verified `ptol` camel actor.
  - **Strict Automated Validation:** 0 missing templates, mixins, actors, icons, music, or wallsets; 107/107 XMLs, 6/6 JSONs, and all JS modules pass syntax checks.
- **Phase E — Localization 100%:**
  - Added 12 loading tips + 2 main-menu branding strings (`ar.public-gui-other.po`) + 32 Arab civ/tech/hero/building strings (`ar.public-civilizations.po`).
  - Both pristine logical POs (`l10n-ar/`) and visual-shaped POs (`l10n-ar-shaped/`) are maintained at **100.00%** with `fuzzy=0`.

---

## 3. Known Limitations & Honest Verification Status

### Verified in this VM
- Baseline APK SHA-256 match, v3 signature, 16KB page alignment.
- Full Arabic PO audit (all files 100.00%, 0 fuzzy, 0 tag diffs, all placeholder call sites verified against JS).
- Font glyph coverage verified with `fc-query` (`DejaVuSans.ttf`: 0/144 missing vs `FreeSans.ttf`: 50/144 missing).
- Arabic pre-shaping visually verified with Pillow `Layout.BASIC` (no-HarfBuzz) simulation PNG.
- All 107 overlay XMLs, 6 JSONs, JS modules, and Arab civ asset references strictly validated.
- `aapt2` resource IDs verified identical (`0x7f010000`–`0x7f030000`).
- Rebuilt APK signature (`apksigner` v3), 16KB alignment (`zipalign -c -P 16 4`), and `data-manifest.json` hashes verified.

### Partial / Known Limitations
- **4 rare fallback error strings** inside `LauncherActivity` bytecode (`classes.dex`) remain in Indonesian (`"Diperlukan sedikitnya 2,1 GB..."`, `"Persiapan dihentikan"`, `"Tidak dapat membuat"`, `"Verifikasi data gagal"`). Changing those requires recompiling `LauncherActivity.java` from `0ad-0.28.0-android.5-source`.
- **Pre-shaped Arabic line wrapping:** Single-line labels, buttons, titles, and short tooltips render cleanly RTL; very long multi-line paragraphs wrapped dynamically by 0 A.D.'s LTR `CGUIText` box can display wrapped lines bottom-to-top until HarfBuzz/FriBidi is compiled into `libpyrogenesis.so`.
- **Native touch sensitivity / haptics / inertia / adaptive quality:** Requires modifying C++/Java port source (`0ad-0.28.0-android.5-source`) and NDK r27c rebuild (not present in this VM).
- **Signing key:** v2 APK is signed with a new local RSA-2048 key (`keys/crown-of-dust-release.jks`), so uninstall the older baseline APK before installing v2.
- **Google Drive quota:** Account quota is **13.7 GB / 15.0 GB** (**1.3 GB free**), so a full second 1.9 GB split APK cannot be uploaded until space is freed or existing old parts are replaced.

### Unverified (Requires Physical POCO X7 Pro)
- No physical Android device (`adb devices` empty) and no `/dev/kvm` emulator exist in this VM.
- **Phase A on-device playtesting, real screenshots, touch feel, FPS, thermals, and battery drain are UNVERIFIED** until installed on the user's POCO X7 Pro.

---

## 4. Phase A On-Device Test Checklist (POCO X7 Pro)
1. Uninstall previous `0 A.D.` / `Crown of Dust` APK if installed (different signing key).
2. Ensure **≥ 6 GB free storage**. Install `crown-of-dust-v2-arm64.apk`.
3. Launch and screenshot:
   - **Launcher screen:** Confirm Arabic title `تاج الغبار`, new golden crown icon, Arabic progress bar & `ابدأ اللعب`.
   - **Main menu:** Confirm Petra background art, larger thumb buttons, connected Arabic letters (no tofu boxes `□□□`, no reversed words).
   - **Game setup:** Confirm default map size is Small (`192`), and **`العرب (الأنباط)`** appears with its Nabataean rosette emblem.
   - **Loading screen:** Confirm Arabic Crown of Dust tip.
   - **In-game HUD:** Confirm `48px` top bar, no clipped selection/alert/stance/queue/research/group buttons, readable resources & population.
   - **Pause menu & Settings:** Confirm wider pause menu, working buttons, test Low/Medium graphics presets.
   - **Results screen:** Complete or resign a short match and check Arabic statistics.
4. Record: FPS on Small/Medium maps, warmth/heat after 10 min, any crashes, and any long wrapped Arabic paragraph bugs.
5. Note the top 10 weakest visual/UX points worst-first for the next iteration.

---

## 5. How to Rebuild Everything From Zero
```bash
# 1. Place verified baseline APK at crown-of-dust/crown-of-dust.orig.apk
#    (or rebuild from 0ad-0.28.0-android.5-source + build-apk-manual.sh)
# 2. Run asset preparation (icon, bg, emblem, Arabic strings.xml, DejaVuSans fonts)
python3 tools/prepare_assets.py
# 3. Generate mobile-first UI overlay + fixed HUD + Small map default + tips
python3 tools/build_mobile_ui.py
# 4. Generate & strictly validate playable Arab (Nabataean) civilization
python3 tools/build_arab_civ.py
# 5. Shape all PO files, inject 16/16 public POs + fonts, strip stale XMBs,
#    update data-manifest.json, zipalign -P 16, sign v2+v3, and verify
python3 tools/build_crown_of_dust.py
```
