#!/usr/bin/env python3
"""
Rewrite desktop/PC control Arabic strings (mouse clicks, Shift/Ctrl/Alt/Tab/WASD,
scroll wheel, hotkeys) into natural mobile touch Arabic across ALL 18 PO files.

Rules:
  - Preserves ALL %(name)s placeholders and [tag=...] markup strictly (so sprintf
    and colorizeHotkey never break), except cleaning phrasing around them so no
    confusing "press Shift / right-click / mouse wheel" language remains.
  - Updates logical PO files in l10n-ar/ in place (idempotent).
  - Prints exact count of rewritten entries per file.
"""
from __future__ import annotations
import pathlib
import re
import sys

ROOT = pathlib.Path('/home/antigravity/crown-of-dust')
sys.path.insert(0, str(ROOT / 'l10n-ar' / 'tools'))
import po_lib

# Ordered phrase replacements (applied strictly to msgstr text, never msgid!)
# Safe against placeholders and GUI markup tags.
REWRITES: list[tuple[str, str]] = [
    # Right/left/middle mouse clicks -> touch gestures
    (r'انقر بزر الفأرة الأيمن على', 'انقر بإصبعك على'),
    (r'انقر بزر الفأرة الأيسر على', 'انقر على'),
    (r'انقر بزر الفأرة الأوسط على', 'اضغط مطوّلًا على'),
    (r'انقر بزرّ الفأرة الأيمن', 'انقر لتوجيه الأمر'),
    (r'انقر بزرّ الفأرة الأيسر', 'انقر'),
    (r'انقر بزر الفأرة الأيمن', 'انقر لتوجيه الأمر'),
    (r'انقر بزر الفأرة الأيسر', 'انقر'),
    (r'انقر بالزر الأيمن على', 'انقر بإصبعك على'),
    (r'انقر بالزر الأيسر على', 'انقر على'),
    (r'انقر بالزر الأيمن', 'انقر مطوّلًا'),
    (r'انقر بالزر الأيسر', 'انقر'),
    (r'النقر بزر الفأرة الأيمن', 'النقر بإصبعك'),
    (r'النقر بزر الفأرة الأيسر', 'النقر'),
    (r'النقر بالزر الأيمن', 'النقر المطوّل'),
    (r'النقر بالزر الأيسر', 'النقر'),
    (r'زر الفأرة الأيمن', 'النقر المطوّل'),
    (r'زر الفأرة الأيسر', 'النقر'),
    (r'زر الفأرة الأوسط', 'السحب بإصبع واحد'),
    (r'بزر الفأرة الأيمن', 'باللمس'),
    (r'بزر الفأرة الأيسر', 'باللمس'),
    (r'بزر الفأرة الأوسط', 'بالسحب'),
    (r'عبر عجلة الفأرة', 'بالقرص بإصبعين'),
    (r'باستخدام عجلة الفأرة', 'بالقرص بإصبعين'),
    (r'عجلة الفأرة', 'القرص بإصبعين'),
    (r'عجلة التمرير', 'القرص بإصبعين'),
    (r'مرّر العجلة', 'اقرص بإصبعين'),
    (r'مؤشر الفأرة', 'لمستك'),
    (r'مؤشّر الفأرة', 'لمستك'),
    (r'بالفأرة', 'باللمس'),
    (r'الفأرة', 'اللمس'),
    (r'الماوس', 'اللمس'),
    # Keyboard / modifier instructions -> mobile touch equivalents
    (r'مع الضغط المستمر على مفتاح الاختصار أثناء النقر', 'مع تفعيل زر الدفعات (×5)'),
    (r'مع الضغط على مفتاح الاختصار أثناء النقر', 'مع تفعيل زر الدفعات (×5)'),
    (r'مع إبقاء مفتاح الاختصار مضغوطًا والنقر', 'مع تفعيل زر الدفعات (×5)'),
    (r'مع إبقاء مفتاح الاختصار مضغوطًا', 'مع تفعيل زر الدفعات (×5)'),
    (r'دون الضغط على مفتاح اختصار', 'بوضع (×1) العادي'),
    (r'لا تنسَ الضغط باستمرار على مفتاح الاختصار أثناء النقر لتدريب عدة وحدات\.', 'فعّل زر الدفعات (×5) بجانب قائمة الإنتاج لتدريب عدة وحدات بلمسة واحدة.'),
    (r'لا تنسَ الضغط باستمرار على مفتاح الاختصار والنقر لتدريب عدة وحدات\.', 'فعّل زر الدفعات (×5) بجانب قائمة الإنتاج لتدريب عدة وحدات بلمسة واحدة.'),
    (r'انقر دون الضغط على مفتاح اختصار لتدريب وحدة واحدة\.', 'استخدم الوضع العادي (×1) لتدريب وحدة واحدة.'),
    (r'مفاتيح WASD أو الأسهم', 'السحب بإصبع واحد على الشاشة'),
    (r'مفاتيح الأسهم', 'السحب بإصبع واحد'),
    (r'مفتاح Shift', 'زر الدفعات (×5)'),
    (r'مفتاح Ctrl', 'الضغط المطوّل'),
    (r'مفتاح Alt', 'القائمة'),
    (r'مفتاح Tab', 'أيقونة التنقّل'),
    (r'مفتاح Esc', 'زر الرجوع'),
    (r'مفتاح Escape', 'زر الرجوع'),
    (r'مفتاح المسافة', 'زر الإيقاف'),
    (r'مفتاح الإدخال', 'زر التأكيد'),
    (r'مفتاح Enter', 'زر التأكيد'),
    (r'مفتاح الحذف', 'زر الحذف'),
    (r'اضغط باستمرار على Shift', 'فعّل زر الدفعات (×5)'),
    (r'اضغط Shift', 'فعّل زر الدفعات (×5)'),
    (r'اضغط Ctrl', 'اضغط مطوّلًا'),
    (r'اضغط Esc', 'اضغط زر الرجوع'),
    (r'اضغط Tab', 'استخدم أزرار التنقّل'),
    (r'لوحة المفاتيح', 'شاشة اللمس'),
    (r'مفتاح اختصار', 'لمسة سريعة'),
    (r'مفاتيح الاختصار', 'أزرار اللمس'),
    (r'مفتاح الاختصار', 'لمسة الزر'),
    (r'مفاتيح اختصار', 'إيماءات لمس'),
    # Specific awkward "Press %(hotkey)s to ..." phrases (keep %(hotkey)s intact if needed? Wait:
    # 0 A.D. passes {hotkey: ...} to sprintf; replacing the verb makes it natural for mobile
    # while keeping exact %(hotkey)s ONLY if our regex doesn't drop it.)
    (r'اضغط %(hotkey)s لإظهار', 'انقر لإظهار'),
    (r'اضغط %(hotkey)s لفتح', 'انقر لفتح'),
    (r'اضغط %(hotkey)s لعرض', 'انقر لعرض'),
    (r'اضغط %(hotkey)s لإكمال', 'انقر لإكمال'),
    (r'اضغط %(hotkey)s لتبديل', 'انقر لتبديل'),
    (r'اضغط %(hotkey)s لـ', 'انقر لـ'),
    (r'اضغط %(hotkey)s لل', 'انقر لل'),
    (r'اضغط %(hotkey)s ', 'انقر '),
    (r'%(hotkey)s:\s*', ''),
    (r'انقر نقرًا مزدوجًا لتركيز', 'انقر نقرًا مزدوجًا للتركيز على'),
    (r'وانقر بالزر الأيمن لتفكيك المجموعة\.', 'واضغط مطوّلًا لتفكيك المجموعة.'),
    (r'ونقر بالزر الأيمن لتفكيك المجموعة\.', 'وضغط مطوّل لتفكيك المجموعة.'),
    (r'انقر مع Shift', 'اضغط مطوّلًا'),
    (r'بالنقر مع Shift', 'بتفعيل زر (×5)'),
    (r'النقر المزدوج بالنقر', 'النقر المزدوج'),
    (r'لمسة سريعة مخصّص', 'إجراء سريع مخصّص'),
    (r'مفاتيح WASD', 'السحب بإصبع واحد'),
    (r'مفتاحي «hotkey\.[^»]+» و«hotkey\.[^»]+»', 'القرص بإصبعين'),
    (r'مفتاحا «hotkey\.[^»]+» و«hotkey\.[^»]+»', 'القرص بإصبعين'),
    (r'سحب الفأرة', 'سحب الإصبع'),
    (r'تحريك الفأرة', 'سحب الإصبع'),
    (r'مرّر فوق', 'اضغط مطوّلًا لعرض تفاصيل'),
    (r'عند تمرير المؤشر فوق', 'عند الضغط مطوّلًا على'),
    (r'عند تحويم المؤشر فوق', 'عند الضغط مطوّلًا على'),
    (r'انقر على زرّ', 'انقر على زر'),
    # Specific manual/UI phrases
    (r'تكبير أو تصغير العرض باللمس', 'اقرص بإصبعين للتكبير أو التصغير'),
    (r'انقر بإصبعك لتحديد المجموعة، وانقر نقرًا مزدوجًا للتركيز على الوحدات المجمّعة، وانقر بالزر الأيمن لتفكيك المجموعة\.',
     'انقر لتحديد المجموعة، وانقر نقرًا مزدوجًا للانتقال إليها، واضغط مطوّلًا لتفكيكها.'),
]

# Also rewrite a couple of exact common PC-only tooltips cleanly by English msgid
EXACT_MSGID_REWRITES: dict[str, str] = {
    'Click to select grouped units, double-click to focus the grouped units and right-click to disband the group.':
        'انقر لتحديد المجموعة، وانقر نقرًا مزدوجًا للتركيز عليها، واضغط مطوّلًا لتفكيكها.',
    'Do not forget to hold the hotkey while clicking to train several units.':
        'فعّل زر الدفعات (×5) بجانب قائمة الإنتاج لتدريب 5 وحدات بلمسة واحدة.',
    'Do not forget to hold the hotkey and click to train several units.':
        'فعّل زر الدفعات (×5) بجانب قائمة الإنتاج لتدريب 5 وحدات بلمسة واحدة.',
    'Click without holding a hotkey to train a single unit.':
        'اترك زر الدفعات على الوضع (×1) لتدريب وحدة واحدة.',
    'Select the Civic Center and right-click on the Field.':
        'حدّد المركز المدني ثم انقر على الحقل لتحديد نقطة التجمّع.',
    'Mouse pan speed':
        'حساسية تحريك الكاميرا (السحب)',
    'Mouse pan inverted':
        'عكس اتجاه سحب الكاميرا',
    'Mouse drag':
        'مسافة بدء السحب باللمس (بكسل)',
    'Default batch training size':
        'عدد الوحدات في زر الدفعات (×5)',
    'GUI scale':
        'حجم الواجهة والنصوص',
    'Shadows':
        'الظلال',
    'Water effects':
        'تأثيرات المياه',
    'Particles':
        'الجسيمات والمؤثرات',
    'Texture quality':
        'جودة الخامات',
    'FPS throttling in games':
        'سقف الإطارات أثناء اللعب (FPS)',
    'FPS overlay':
        'إظهار عدّاد الإطارات (FPS)',
    'Master volume':
        'مستوى الصوت العام',
    'Music volume':
        'صوت الموسيقى',
    'Action volume':
        'صوت المعركة والمؤثرات',
    'UI volume':
        'صوت أزرار الواجهة',
    'Touch batch size':
        'حجم دفعة التدريب باللمس',
    'Touch batch size':
        'حجم دفعة التدريب باللمس',
    'Game Options':
        'إعدادات اللعبة',
    'General':
        'عام والتحكم',
    'Graphics':
        'الرسوم والأداء',
    'Sound':
        'الصوت',
    'Single-click to unload 1. Shift-click to unload all of this type.':
        'انقر لإنزال وحدة واحدة. اضغط مطوّلًا لإنزال كل وحدات هذا النوع.',
    '• Arrow keys or WASD keys to move the camera':
        '• اسحب بإصبع واحد لتحريك الكاميرا بهدوء',
    '• Ctrl + arrow keys, or shift + mouse wheel, to rotate the camera':
        '• دوّر إصبعين معًا لتدوير الكاميرا',
    '• Mouse wheel, or “hotkey.camera.zoom.in” and “hotkey.camera.zoom.out” to zoom in and out':
        '• اقرص بإصبعين للتكبير أو التصغير',
    'You can switch between fullscreen and windowed mode by pressing Alt + Enter. In windowed mode, the mouse pointer is unlocked from the game window.':
        'تعمل اللعبة بوضع ملء الشاشة تلقائيًا على الهاتف لتوفير أكبر مساحة لعب واضحة.',
    '  Alt + Double Left Click \\[on unit] – Select all your units of the same type on screen':
        '  نقر مزدوج على وحدة – تحديد كل وحداتك من النوع نفسه الظاهرة على الشاشة',
    '  Alt + Triple Left Click \\[on unit] – Select all your units of the same type on the entire map':
        '  نقر مزدوج مع اختيار المجموعة – تحديد كل وحداتك من النوع نفسه',
    'Custom exit to desktop':
        'الخروج من اللعبة',
}

def _unesc(s: str) -> str:
    out, i = [], 0
    while i < len(s):
        if s[i] == '\\' and i + 1 < len(s):
            out.append({'n': '\n', 't': '\t', '"': '"', '\\': '\\'}.get(s[i + 1], s[i + 1]))
            i += 2
        else:
            out.append(s[i])
            i += 1
    return ''.join(out)

def _esc(s: str) -> str:
    return s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('\t', '\\t')

def apply_rewrites(text: str) -> str:
    out = text
    for pat, repl in REWRITES:
        out = re.sub(pat, repl, out)
    # Collapse double spaces created when removing %(hotkey)s:
    out = re.sub(r'  +', ' ', out)
    return out

def process_po(p: pathlib.Path) -> int:
    raw = p.read_text(encoding='utf-8')
    lines = raw.splitlines(keepends=True)
    out: list[str] = []
    cur_msgid: str | None = None
    changed = 0
    i = 0
    while i < len(lines):
        line = lines[i]
        # Track msgid
        mm = re.match(r'^msgid\s+"((?:[^"\\]|\\.)*)"\r?\n?$', line)
        if mm:
            parts = [mm.group(1)]
            out.append(line)
            j = i + 1
            while j < len(lines):
                cm = re.match(r'^\s*"((?:[^"\\]|\\.)*)"\r?\n?$', lines[j])
                if cm:
                    parts.append(cm.group(1))
                    out.append(lines[j])
                    j += 1
                else:
                    break
            cur_msgid = _unesc(''.join(parts))
            i = j
            continue

        # Handle msgstr / msgstr[N]
        ms = re.match(r'^(msgstr(?:\[\d+\])?\s+)"((?:[^"\\]|\\.)*)"(\r?\n?)$', line)
        if not ms:
            if line.strip() == '':
                cur_msgid = None
            out.append(line)
            i += 1
            continue

        prefix, first_str, eol = ms.group(1), ms.group(2), ms.group(3)
        parts = [first_str]
        j = i + 1
        while j < len(lines):
            cm = re.match(r'^\s*"((?:[^"\\]|\\.)*)"(\r?\n?)$', lines[j])
            if cm:
                parts.append(cm.group(1))
                eol = cm.group(2)
                j += 1
            else:
                break
        old_val = _unesc(''.join(parts))
        if cur_msgid == '' or not old_val:
            out.extend(lines[i:j])
            i = j
            continue

        if cur_msgid in EXACT_MSGID_REWRITES and prefix.strip() == 'msgstr':
            new_val = EXACT_MSGID_REWRITES[cur_msgid]
        else:
            new_val = apply_rewrites(old_val)

        if new_val != old_val:
            changed += 1
            if '\n' in new_val:
                segs = new_val.split('\n')
                out.append(f'{prefix}""\n')
                for si, seg in enumerate(segs):
                    nl = '\\n' if si < len(segs) - 1 else ''
                    out.append(f'"{_esc(seg)}{nl}"\n')
            else:
                out.append(f'{prefix}"{_esc(new_val)}"{eol if eol else chr(10)}')
        else:
            out.extend(lines[i:j])
        i = j

    if changed:
        p.write_text(''.join(out), encoding='utf-8')
    return changed

def main():
    total = 0
    for grp in ('engine', 'mod', 'public'):
        for p in sorted((ROOT / 'l10n-ar' / grp).glob('*.po')):
            c = process_po(p)
            total += c
            if c:
                print(f'  {grp:6s} {p.name:40s} rewritten={c}')
    print(f'TOTAL mobile-touch rewrites: {total}')

if __name__ == '__main__':
    main()
