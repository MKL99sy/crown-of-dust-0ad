#!/usr/bin/env python3
"""
Master reproducible builder for Crown of Dust v2 (تاج الغبار — 0 A.D. R28 Arabic Mobile Edition).

Fixes all 4 critical baseline APK bugs + applies Phases B/C/D/E:
  1. Injects ALL 16/16 ar.public-*.po files (baseline only had 3/16!) + latest mod-selector & engine POs
  2. Bundles DejaVuSans.ttf + DejaVuSans-Bold.ttf (0/144 missing chars vs FreeSans 50/144!)
     and configures [fonts.ar.sans] in default.cfg
  3. Pre-shapes & BiDi-reorders Arabic PO strings into visual order for 0 A.D. R28's FreeType renderer
     (keeping pristine logical-order PO files untouched in l10n-ar/)
  4. Removes stale .xml.cached.xmb for EVERY modified XML so Pyrogenesis actually loads touch/UI edits
  5. Fixes all 6 HUD clipping/overlap bugs + mobile-first Main Menu + Small map default + loading tips
  6. Adds playable Arab (Nabataean) civilization (32 structures, 52 units, 3 techs, emblem, Petra wonder)
  7. Replaces Indonesian launcher resources.arsc + generic 0 A.D. icon with Arabic Crown of Dust assets
  8. Recomputes exact size + sha256 in assets/data-manifest.json
  9. Packs uncompressed archives/libs/resources, zipaligns to 16KB pages, signs with apksigner v3
"""
from __future__ import annotations
import hashlib
import io
import json
import pathlib
import re
import shutil
import subprocess
import sys
import zipfile

ROOT = pathlib.Path('/home/antigravity/crown-of-dust')
sys.path.insert(0, str(ROOT / 'tools'))
sys.path.insert(0, str(ROOT / 'l10n-ar' / 'tools'))

import po_lib
import shape_ar_for_0ad as sh

ORIG_APK = ROOT / 'crown-of-dust.orig.apk'
SRC_APK = ROOT / 'crown-of-dust.apk'
MOD_DIR = ROOT / 'mod' / 'crown-of-dust'
FONT_OVERLAY = ROOT / 'mod_zip_overlay' / 'fonts'
L10N_LOGICAL = ROOT / 'l10n-ar'
L10N_SHAPED = ROOT / 'l10n-ar-shaped'
WORK = ROOT / 'repack_work'
OUT_APK = ROOT / 'crown-of-dust-v4-arm64.apk'
BT = pathlib.Path('/opt/android-sdk/build-tools/35.0.0')
RES_APK = ROOT / 'build_res' / 'res.apk'


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(4 * 1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def po_esc(s: str) -> str:
    return s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('\t', '\\t')


def append_new_po_entries(po_path: pathlib.Path, pairs: list[tuple[str, str]], tag: str) -> int:
    text = po_path.read_text(encoding='utf-8')
    existing = set()
    for block in po_lib.entries(text):
        mid = po_lib.msgid(block)
        if mid is not None:
            existing.add(mid)
    added = []
    for mid, mstr in pairs:
        if mid not in existing:
            existing.add(mid)
            added.append(f'\n#: {tag}\nmsgid "{po_esc(mid)}"\nmsgstr "{po_esc(mstr)}"\n')
    if added:
        po_path.write_text(text.rstrip('\n') + '\n' + ''.join(added), encoding='utf-8')
    return len(added)


def step_1_update_and_shape_pos() -> dict[str, int]:
    print('=== Step 1: Updating & shaping Arabic PO files ===')
    tips = json.loads((ROOT / 'tools' / 'cod_tips.json').read_text(encoding='utf-8'))
    tips_ar = [
        ("Crown of Dust Tip: Pinch with two fingers to zoom smoothly, and drag with one finger to pan the battlefield.",
         "نصيحة تاج الغبار: اقرص بإصبعين للتكبير والتصغير بسلاسة، واسحب بإصبع واحد لتحريك ساحة المعركة."),
        ("Crown of Dust Tip: Double-tap a unit to select all visible units of the same type.",
         "نصيحة تاج الغبار: انقر نقرًا مزدوجًا على وحدة لتحديد كل الوحدات المماثلة الظاهرة على الشاشة."),
        ("Crown of Dust Tip: Press and hold for 0.38s then drag to draw a selection box around your army.",
         "نصيحة تاج الغبار: اضغط مطوّلًا لـ 0.38 ثانية ثم اسحب لرسم صندوق تحديد حول جيشك."),
        ("Crown of Dust Tip: Tap quickly with two fingers to deselect everything or cancel building placement.",
         "نصيحة تاج الغبار: انقر سريعًا بإصبعين لإلغاء التحديد بالكامل أو إلغاء وضع البناء."),
        ("Crown of Dust Tip: When placing a building or wall, drag the preview and double-tap to confirm.",
         "نصيحة تاج الغبار: عند وضع مبنى أو سور، اسحب المعاينة ثم انقر نقرًا مزدوجًا للتأكيد."),
        ("Crown of Dust Tip: Start with Small maps for smooth 60 FPS battles and lower battery usage on phones.",
         "نصيحة تاج الغبار: ابدأ بالخرائط الصغيرة لمعارك سلسة بسرعة 60 إطارًا واستهلاك بطارية أقل."),
        ("Crown of Dust Tip: Arabs (Nabataeans) excel at desert trade routes and fast camel cavalry.",
         "نصيحة تاج الغبار: يبرع العرب (الأنباط) في طرق التجارة الصحراوية وفرسان الإبل السريعين."),
        ("Crown of Dust Tip: Build Markets far apart to maximize Nabataean caravan trade profits.",
         "نصيحة تاج الغبار: ابنِ الأسواق متباعدة لتعظيم أرباح قوافل التجارة النبطية."),
        ("Crown of Dust Tip: Keep your Civilians gathering food and wood early to reach Town Phase quickly.",
         "نصيحة تاج الغبار: وجّه المدنيين لجمع الغذاء والخشب مبكرًا للوصول إلى مرحلة البلدة سريعًا."),
        ("Crown of Dust Tip: Adjust UI Scale and shadow quality in Settings to match your screen and temperature.",
         "نصيحة تاج الغبار: عدّل مقياس الواجهة وجودة الظلال من الإعدادات بما يناسب شاشتك وحرارة الهاتف."),
        ('"From the red sandstone canyons of Petra, caravans carried frankincense across three empires." — Crown of Dust',
         '«من خوانق البتراء الصخرية الحمراء، حملت القوافل البخور عبر ثلاث إمبراطوريات.» — تاج الغبار'),
        ('"Save your match from the in-game Menu before switching apps." — Crown of Dust',
         '«احفظ مباراتك من قائمة اللعبة قبل التبديل إلى تطبيق آخر.» — تاج الغبار'),
    ]
    ui_pairs = [
        ("Crown of Dust — Arabic Mobile Edition", "تاج الغبار — الإصدار العربي للهاتف"),
        ("0 A.D. R28 Boiorix · Android port: rfsoftware.it", "0 A.D. R28 Boiorix · بورت أندرويد: rfsoftware.it"),
    ]
    assert len(tips_ar) == len(tips)

    a1 = append_new_po_entries(L10N_LOGICAL / 'public' / 'ar.public-gui-other.po', tips_ar + ui_pairs, 'crown-of-dust/ui')
    arab_pairs = [tuple(x) for x in json.loads((ROOT / 'tools' / 'arab_po_strings.json').read_text(encoding='utf-8'))]
    a2 = append_new_po_entries(L10N_LOGICAL / 'public' / 'ar.public-civilizations.po', arab_pairs, 'crown-of-dust/arab-civ')
    print(f'  Added {a1} UI/tip strings + {a2} Arab civ strings to logical PO files.')

    # Audit logical POs and generate shaped POs
    if L10N_SHAPED.exists():
        shutil.rmtree(L10N_SHAPED)
    counts = {'files': 0, 'total': 0, 'translated': 0, 'fuzzy': 0, 'shaped_msgstrs': 0}
    for group in ('engine', 'mod', 'public'):
        src_dir = L10N_LOGICAL / group
        dst_dir = L10N_SHAPED / group
        for p in sorted(src_dir.glob('*.po')):
            t, tr, f, un = po_lib.parse(str(p))
            counts['files'] += 1
            counts['total'] += t
            counts['translated'] += tr
            counts['fuzzy'] += f
            if tr != t or f:
                raise RuntimeError(f'{p.name}: incomplete ({tr}/{t}, fuzzy={f})')
            sc, tm = sh.shape_po_file(p, dst_dir / p.name)
            counts['shaped_msgstrs'] += sc
            print(f'  {group:6s} {p.name:40s} {tr:4d}/{t:<4d} (shaped {sc} strings)')
    print(f"  TOTAL: {counts['translated']}/{counts['total']} (100.00%), {counts['files']} PO files, fuzzy={counts['fuzzy']}")
    return counts


def step_2_patch_default_cfg(raw_cfg: bytes) -> bytes:
    txt = raw_cfg.decode('utf-8')
    # Add Arabic font section + DejaVuSans fallback in [fonts.sans]
    ar_block = (
        '[fonts.ar.sans]\n'
        'regular = "DejaVuSans.ttf", "FreeSans.ttf"\n'
        'bold = "DejaVuSans-Bold.ttf", "FreeSansBold.ttf"\n'
        'italic = "DejaVuSans.ttf", "FreeSansOblique.ttf"\n\n'
        '[fonts.ar.mono]\n'
        'regular = "DejaVuSansMono.ttf", "FreeMono.ttf"\n\n'
    )
    if '[fonts.ar.sans]' not in txt:
        txt = txt.replace('[fonts.sans]\n', ar_block + '[fonts.sans]\n', 1)
    # Also ensure general sans falls back to DejaVuSans so Arabic glyphs never show tofu even in English UI
    txt = txt.replace(
        'regular = "LinBiolinum_Rah.ttf", "FreeSans.ttf"',
        'regular = "LinBiolinum_Rah.ttf", "DejaVuSans.ttf", "FreeSans.ttf"'
    )
    txt = txt.replace(
        'bold = "LinBiolinum_RBah.ttf", "FreeSansBold.ttf"',
        'bold = "LinBiolinum_RBah.ttf", "DejaVuSans-Bold.ttf", "FreeSansBold.ttf"'
    )
    # Balanced mobile-friendly defaults (matches PerformanceProfile)
    txt = re.sub(r'^shadowquality\s*=.*$', 'shadowquality = -1     ; Mobile default: Low (-1)', txt, flags=re.M)
    txt = re.sub(r'^shadowpcf\s*=.*$', 'shadowpcf = false', txt, flags=re.M)
    txt = re.sub(r'^waterrealdepth\s*=.*$', 'waterrealdepth = false', txt, flags=re.M)
    txt = re.sub(r'^waterrefraction\s*=.*$', 'waterrefraction = false', txt, flags=re.M)
    txt = re.sub(r'^waterreflection\s*=.*$', 'waterreflection = false', txt, flags=re.M)
    txt = re.sub(r'^vsync\s*=.*$', 'vsync = true', txt, flags=re.M)
    # Balanced mobile camera pan sensitivity & tap/drag threshold (Crown of Dust v3.0)
    txt = re.sub(r'^drag\.speed\s*=.*$', 'drag.speed = 0.28                 ; Balanced mobile pan speed (was 0.5)', txt, flags=re.M)
    txt = re.sub(r'^scroll\.speed\s*=.*$', 'scroll.speed = 65.0               ; Balanced scroll speed (was 120.0)', txt, flags=re.M)
    txt = re.sub(r'^rotate\.x\.speed\s*=.*$', 'rotate.x.speed = 0.80', txt, flags=re.M)
    txt = re.sub(r'^rotate\.y\.speed\s*=.*$', 'rotate.y.speed = 1.15', txt, flags=re.M)
    txt = re.sub(r'^rotate\.y\.speed\.wheel\s*=.*$', 'rotate.y.speed.wheel = 0.28', txt, flags=re.M)
    txt = re.sub(r'^zoom\.speed\s*=.*$', 'zoom.speed = 150.0', txt, flags=re.M)
    txt = re.sub(r'^zoom\.speed\.wheel\s*=.*$', 'zoom.speed.wheel = 22.0', txt, flags=re.M)
    txt = re.sub(r'^dragdelta\s*=.*$', 'dragdelta = 10                    ; Mobile touch threshold (was 4)', txt, flags=re.M)
    return txt.encode('utf-8')


def step_3_rebuild_mod_zip(orig_mod_bytes: bytes, out_path: pathlib.Path):
    print('=== Step 3: Rebuilding mod.zip (DejaVuSans Arabic fonts + shaped ar.mod-selector.po) ===')
    overlay: dict[str, bytes] = {}
    for fp in sorted(FONT_OVERLAY.glob('*.ttf')):
        overlay[f'fonts/{fp.name}'] = fp.read_bytes()
    overlay['l10n/ar.mod-selector.po'] = (L10N_SHAPED / 'mod' / 'ar.mod-selector.po').read_bytes()
    drop_xmb = {k + '.cached.xmb' for k in overlay if k.endswith('.xml')}

    with zipfile.ZipFile(io.BytesIO(orig_mod_bytes)) as zin, \
         zipfile.ZipFile(out_path, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zout:
        seen = set()
        for info in zin.infolist():
            if info.filename in drop_xmb:
                continue
            data = overlay.get(info.filename)
            zi = zipfile.ZipInfo(info.filename, date_time=(1980, 1, 1, 0, 0, 0))
            zi.compress_type = info.compress_type
            zout.writestr(zi, data if data is not None else zin.read(info.filename))
            seen.add(info.filename)
        for name, data in sorted(overlay.items()):
            if name not in seen:
                zi = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                zi.compress_type = zipfile.ZIP_DEFLATED
                zout.writestr(zi, data)
    print(f'  mod.zip rebuilt: {out_path.stat().st_size:,} bytes, overlay={len(overlay)} entries')


def step_4_rebuild_public_zip(orig_pub_path: pathlib.Path, out_path: pathlib.Path):
    print('=== Step 4: Rebuilding public.zip (UI overlay + Arab civ + ALL 16/16 shaped AR POs - stale XMBs) ===')
    overlay: dict[str, bytes] = {}
    for p in sorted(MOD_DIR.rglob('*')):
        if p.is_file():
            overlay[p.relative_to(MOD_DIR).as_posix()] = p.read_bytes()
    po_files = sorted((L10N_SHAPED / 'public').glob('ar.*.po'))
    assert len(po_files) == 16, f'Expected 16 public PO files, got {len(po_files)}'
    for p in po_files:
        overlay[f'l10n/{p.name}'] = p.read_bytes()

    drop_xmb = {k + '.cached.xmb' for k in overlay if k.endswith('.xml')}
    dropped_count = 0
    replaced_count = 0
    added_count = 0

    with zipfile.ZipFile(orig_pub_path) as zin, \
         zipfile.ZipFile(out_path, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=5) as zout:
        seen = set()
        for info in zin.infolist():
            fn = info.filename
            if fn in drop_xmb:
                dropped_count += 1
                continue
            zi = zipfile.ZipInfo(fn, date_time=(1980, 1, 1, 0, 0, 0))
            if fn in overlay:
                zi.compress_type = zipfile.ZIP_DEFLATED
                zout.writestr(zi, overlay[fn])
                replaced_count += 1
            else:
                # Copy existing entry quickly preserving compression
                zi.compress_type = info.compress_type
                zout.writestr(zi, zin.read(fn))
            seen.add(fn)
        for name, data in sorted(overlay.items()):
            if name not in seen:
                zi = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                zi.compress_type = zipfile.ZIP_DEFLATED
                zout.writestr(zi, data)
                added_count += 1

    print(
        f'  public.zip rebuilt: {out_path.stat().st_size:,} bytes '
        f'(replaced={replaced_count}, added={added_count}, dropped_stale_xmb={dropped_count}, po_files={len(po_files)})'
    )
    return {'replaced': replaced_count, 'added': added_count, 'dropped_xmb': dropped_count, 'po_files': len(po_files)}


def step_5_repack_and_sign(mod_zip: pathlib.Path, pub_zip: pathlib.Path, cfg_bytes: bytes, eng_po_bytes: bytes):
    print('=== Step 5: Repacking APK, updating data-manifest.json, zipalign -P 16, apksigner v3 ===')
    with zipfile.ZipFile(RES_APK) as rz:
        new_arsc = rz.read('resources.arsc')
        new_icon = rz.read('res/drawable/icon.png')

    replacements = {
        'assets/data/mods/mod/mod.zip': (mod_zip, 0),
        'assets/data/mods/public/public.zip': (pub_zip, 0),
        'resources.arsc': (new_arsc, 0),
        'res/drawable/icon.png': (new_icon, 0),
        'assets/data/config/default.cfg': (cfg_bytes, 8),
        'assets/data/l10n/ar.engine.po': (eng_po_bytes, 8),
    }

    # Update data-manifest.json with exact size + sha256 for every modified data file!
    with zipfile.ZipFile(ORIG_APK) as apk_in:
        manifest = json.loads(apk_in.read('assets/data-manifest.json').decode('utf-8'))
        manifest_map = {e['path']: e for e in manifest}
        for rel_data, src in [
            ('mods/mod/mod.zip', mod_zip),
            ('mods/public/public.zip', pub_zip),
            ('config/default.cfg', cfg_bytes),
            ('l10n/ar.engine.po', eng_po_bytes),
        ]:
            if isinstance(src, pathlib.Path):
                size = src.stat().st_size
                digest = sha256_file(src)
            else:
                size = len(src)
                digest = hashlib.sha256(src).hexdigest()
            manifest_map[rel_data]['size'] = size
            manifest_map[rel_data]['sha256'] = digest
            print(f'  manifest[{rel_data}]: size={size:,}, sha256={digest[:16]}...')
        new_manifest = (json.dumps(manifest, indent=2) + '\n').encode('utf-8')
        replacements['assets/data-manifest.json'] = (new_manifest, 8)

        unsigned_apk = WORK / 'unsigned.apk'
        with zipfile.ZipFile(unsigned_apk, 'w', allowZip64=True) as apk_out:
            for info in apk_in.infolist():
                fn = info.filename
                if fn.startswith('META-INF/'):
                    continue
                if fn in replacements:
                    src, ctype = replacements[fn]
                    zi = zipfile.ZipInfo(fn, date_time=info.date_time)
                    zi.compress_type = ctype
                    if isinstance(src, pathlib.Path):
                        with apk_out.open(zi, 'w', force_zip64=True) as dst, src.open('rb') as f:
                            shutil.copyfileobj(f, dst, 4 * 1024 * 1024)
                    else:
                        apk_out.writestr(zi, src)
                else:
                    zi = zipfile.ZipInfo(fn, date_time=info.date_time)
                    zi.compress_type = info.compress_type
                    apk_out.writestr(zi, apk_in.read(fn))

    aligned_apk = WORK / 'aligned.apk'
    subprocess.run([str(BT / 'zipalign'), '-P', '16', '-f', '4', str(unsigned_apk), str(aligned_apk)], check=True)

    ks_dir = ROOT / 'keys'
    ks_dir.mkdir(parents=True, exist_ok=True)
    ks = ks_dir / 'crown-of-dust-release.jks'
    if not ks.exists():
        subprocess.run([
            'keytool', '-genkeypair', '-noprompt',
            '-keystore', str(ks), '-storepass', 'android', '-keypass', 'android',
            '-alias', 'crown-of-dust', '-keyalg', 'RSA', '-keysize', '2048', '-validity', '10000',
            '-dname', 'CN=Crown of Dust (0 A.D. Arabic Mobile Edition)',
        ], check=True)
        ks.chmod(0o600)

    subprocess.run([
        str(BT / 'apksigner'), 'sign',
        '--ks', str(ks), '--ks-key-alias', 'crown-of-dust',
        '--ks-pass', 'pass:android', '--key-pass', 'pass:android',
        '--v1-signing-enabled', 'false',
        '--v2-signing-enabled', 'true',
        '--v3-signing-enabled', 'true',
        '--out', str(OUT_APK),
        str(aligned_apk),
    ], check=True)

    print('=== Verifying signed APK ===')
    subprocess.run([str(BT / 'apksigner'), 'verify', '--verbose', '--print-certs', str(OUT_APK)], check=True)
    subprocess.run([str(BT / 'zipalign'), '-c', '-P', '16', '4', str(OUT_APK)], check=True)
    print('zipalign 16KB check: OK')
    out_sha = sha256_file(OUT_APK)
    print(f'FINAL APK: {OUT_APK} ({OUT_APK.stat().st_size:,} bytes)')
    print(f'SHA-256:   {out_sha}')
    return out_sha


def main():
    if not ORIG_APK.exists():
        shutil.copyfile(SRC_APK, ORIG_APK)
        print('Backed up original APK to', ORIG_APK)

    WORK.mkdir(parents=True, exist_ok=True)
    po_counts = step_1_update_and_shape_pos()

    with zipfile.ZipFile(ORIG_APK) as apk:
        orig_mod_bytes = apk.read('assets/data/mods/mod/mod.zip')
        orig_cfg_bytes = apk.read('assets/data/config/default.cfg')

    new_cfg_bytes = step_2_patch_default_cfg(orig_cfg_bytes)
    new_eng_po = (L10N_SHAPED / 'engine' / 'ar.engine.po').read_bytes()

    new_mod_zip = WORK / 'mod.zip'
    step_3_rebuild_mod_zip(orig_mod_bytes, new_mod_zip)

    new_pub_zip = WORK / 'public.zip'
    pub_stats = step_4_rebuild_public_zip(ROOT / 'apk_inspect' / 'public.zip', new_pub_zip)

    out_sha = step_5_repack_and_sign(new_mod_zip, new_pub_zip, new_cfg_bytes, new_eng_po)

    report = {
        'apk': str(OUT_APK),
        'size_bytes': OUT_APK.stat().st_size,
        'sha256': out_sha,
        'po_counts': po_counts,
        'public_zip_stats': pub_stats,
    }
    (ROOT / 'build_v2_report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    print('\nALL DONE! Report written to build_v2_report.json')


if __name__ == '__main__':
    main()
