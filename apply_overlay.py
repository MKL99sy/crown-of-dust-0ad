#!/usr/bin/env python3
"""Inject Crown of Dust overlay (Arabic .po + touch GUI) into game data zips.
Backs up originals once as .orig. Idempotent: rebuilds from .orig each run."""
import zipfile, os, shutil, pathlib
ROOT = pathlib.Path(__file__).parent
DATA = ROOT/'upstream/0ad-0.28.0-data/0ad-0.28.0/binaries/data'
SRC = ROOT/'upstream/0ad-0.28.0'

def rebuild(zip_path, overlay: dict):
    orig = zip_path.with_suffix(zip_path.suffix + '.orig')
    if not orig.exists():
        shutil.copyfile(zip_path, orig)
    tmp = zip_path.with_suffix('.tmp.zip')
    with zipfile.ZipFile(orig) as zin, zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as zout:
        seen=set()
        for info in zin.infolist():
            data = overlay.get(info.filename)
            zout.writestr(info.filename, data if data is not None else zin.read(info.filename))
            seen.add(info.filename)
        for name,data in overlay.items():
            if name not in seen:
                zout.writestr(name,data)
    tmp.replace(zip_path)
    print(zip_path.name,'overlay entries:',len(overlay))

# public.zip overlay: mod files + ar public po
overlay={}
mod_root=ROOT/'mod/crown-of-dust'
for p in mod_root.rglob('*'):
    if p.is_file():
        overlay[p.relative_to(mod_root).as_posix()]=p.read_bytes()
for p in (ROOT/'l10n-ar/public').glob('ar.*.po'):
    overlay['l10n/'+p.name]=p.read_bytes()
rebuild(DATA/'mods/public/public.zip', overlay)

# mod.zip overlay: ar mod-selector
overlay2={}
for p in (ROOT/'l10n-ar/mod').glob('ar.*.po'):
    overlay2['l10n/'+p.name]=p.read_bytes()
rebuild(DATA/'mods/mod/mod.zip', overlay2)

# engine ar po into source l10n (packed by pack-data.py)
shutil.copyfile(ROOT/'l10n-ar/engine/ar.engine.po', SRC/'binaries/data/l10n/ar.engine.po')
print('engine ar.engine.po installed')
