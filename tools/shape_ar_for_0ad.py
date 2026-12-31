#!/usr/bin/env python3
"""
Deterministic Arabic contextual shaper + line-aware BiDi converter for 0 A.D. R28.

Why this exists:
  0 A.D. Release 28 ("Boiorix") renders text via FreeType direct glyph lookup
  without HarfBuzz/FriBidi/ICU Arabic shaping in CTextRenderer. Feeding raw
  logical-order Arabic results in disconnected, reversed letters.

What this script does:
  - Shapes Arabic base letters (U+0621..U+064A) into Presentation Forms B
    (U+FE80..U+FEFC) including mandatory Lam-Alef ligatures.
  - Preserves ALL %(name)s / %s / %d / {0} placeholders, [tag=...] / [/tag]
    GUI markup tags, and ASCII/Latin/digit runs in exact LTR order.
  - Handles multi-line strings line-by-line without scrambling line order.
  - Mirrors paired punctuation inside RTL context: ( ) [ ] « » etc. (never tags).
  - Keeps pristine logical-order PO files untouched as the source of truth.
"""
from __future__ import annotations
import pathlib
import re
import sys

# Arabic letter -> (isolated, final, initial, medial) in Presentation Forms B.
# None means the letter does not have that positional form (right-joining only).
FORMS: dict[int, tuple[int, int | None, int | None, int | None]] = {
    0x0621: (0xFE80, None,   None,   None),    # HAMZA
    0x0622: (0xFE81, 0xFE82, None,   None),    # ALEF WITH MADDA ABOVE
    0x0623: (0xFE83, 0xFE84, None,   None),    # ALEF WITH HAMZA ABOVE
    0x0624: (0xFE85, 0xFE86, None,   None),    # WAW WITH HAMZA ABOVE
    0x0625: (0xFE87, 0xFE88, None,   None),    # ALEF WITH HAMZA BELOW
    0x0626: (0xFE89, 0xFE8A, 0xFE8B, 0xFE8C),  # YEH WITH HAMZA ABOVE
    0x0627: (0xFE8D, 0xFE8E, None,   None),    # ALEF
    0x0628: (0xFE8F, 0xFE90, 0xFE91, 0xFE92),  # BEH
    0x0629: (0xFE93, 0xFE94, None,   None),    # TEH MARBUTA
    0x062A: (0xFE95, 0xFE96, 0xFE97, 0xFE98),  # TEH
    0x062B: (0xFE99, 0xFE9A, 0xFE9B, 0xFE9C),  # THEH
    0x062C: (0xFE9D, 0xFE9E, 0xFE9F, 0xFEA0),  # JEEM
    0x062D: (0xFEA1, 0xFEA2, 0xFEA3, 0xFEA4),  # HAH
    0x062E: (0xFEA5, 0xFEA6, 0xFEA7, 0xFEA8),  # KHAH
    0x062F: (0xFEA9, 0xFEAA, None,   None),    # DAL
    0x0630: (0xFEAB, 0xFEAC, None,   None),    # THAL
    0x0631: (0xFEAD, 0xFEAE, None,   None),    # REH
    0x0632: (0xFEAF, 0xFEB0, None,   None),    # ZAIN
    0x0633: (0xFEB1, 0xFEB2, 0xFEB3, 0xFEB4),  # SEEN
    0x0634: (0xFEB5, 0xFEB6, 0xFEB7, 0xFEB8),  # SHEEN
    0x0635: (0xFEB9, 0xFEBA, 0xFEBB, 0xFEBC),  # SAD
    0x0636: (0xFEBD, 0xFEBE, 0xFEBF, 0xFEC0),  # DAD
    0x0637: (0xFEC1, 0xFEC2, 0xFEC3, 0xFEC4),  # TAH
    0x0638: (0xFEC5, 0xFEC6, 0xFEC7, 0xFEC8),  # ZAH
    0x0639: (0xFEC9, 0xFECA, 0xFECB, 0xFECC),  # AIN
    0x063A: (0xFECD, 0xFECE, 0xFECF, 0xFED0),  # GHAIN
    0x0640: (0x0640, 0x0640, 0x0640, 0x0640),  # TATWEEL (joins both sides)
    0x0641: (0xFED1, 0xFED2, 0xFED3, 0xFED4),  # FEH
    0x0642: (0xFED5, 0xFED6, 0xFED7, 0xFED8),  # QAF
    0x0643: (0xFED9, 0xFEDA, 0xFEDB, 0xFEDC),  # KAF
    0x0644: (0xFEDD, 0xFEDE, 0xFEDF, 0xFEE0),  # LAM
    0x0645: (0xFEE1, 0xFEE2, 0xFEE3, 0xFEE4),  # MEEM
    0x0646: (0xFEE5, 0xFEE6, 0xFEE7, 0xFEE8),  # NOON
    0x0647: (0xFEE9, 0xFEEA, 0xFEEB, 0xFEEC),  # HEH
    0x0648: (0xFEED, 0xFEEE, None,   None),    # WAW
    0x0649: (0xFEEF, 0xFEF0, None,   None),    # ALEF MAKSURA
    0x064A: (0xFEF1, 0xFEF2, 0xFEF3, 0xFEF4),  # YEH
}

# Lam + Alef ligatures: (alef_cp) -> (isolated, final)
LAM_ALEF: dict[int, tuple[int, int]] = {
    0x0622: (0xFEF5, 0xFEF6),
    0x0623: (0xFEF7, 0xFEF8),
    0x0625: (0xFEF9, 0xFEFA),
    0x0627: (0xFEFB, 0xFEFC),
}

TASHKEEL = set(range(0x064B, 0x0660)) | {0x0670}

MIRROR = {
    '(': ')', ')': '(',
    '[': ']', ']': '[',
    '{': '}', '}': '{',
    '<': '>', '>': '<',
    '«': '»', '»': '«',
}

# Tokens that must NEVER be reversed or broken: GUI tags & printf placeholders.
TAG_OR_PH_RE = re.compile(
    r'(\[/?(?:font|color|icon|b|i|u)(?:=[^\]]*)?\]|%\([^)]+\)[sdif]|%[sd]|\{\d+\})'
)
# Matches RTL Arabic words/runs vs LTR runs (Latin/digits/placeholders/symbols).
def _is_arabic_char(ch: str) -> bool:
    cp = ord(ch)
    return (
        (0x0600 <= cp <= 0x06FF)
        or (0x0750 <= cp <= 0x077F)
        or (0xFB50 <= cp <= 0xFEFF)
    )


def _is_transparent(ch: str) -> bool:
    return ord(ch) in TASHKEEL


def _prev_joins_next(chars: list[str], i: int) -> bool:
    j = i - 1
    while j >= 0 and _is_transparent(chars[j]):
        j -= 1
    if j < 0:
        return False
    f = FORMS.get(ord(chars[j]))
    return bool(f and f[2] is not None)


def _next_joins_prev(chars: list[str], i: int) -> bool:
    j = i + 1
    while j < len(chars) and _is_transparent(chars[j]):
        j += 1
    if j >= len(chars):
        return False
    f = FORMS.get(ord(chars[j]))
    return bool(f and f[1] is not None)


def shape_arabic_chars(text: str) -> str:
    """Replace Arabic letters with contextual Presentation Forms B (still logical order)."""
    # First collapse transparent tashkeel only when checking adjacency; keep them attached.
    chars = list(text)
    out: list[str] = []
    n = len(chars)
    i = 0
    while i < n:
        cp = ord(chars[i])
        # Handle Lam + (optional tashkeel) + Alef ligature
        if cp == 0x0644:
            k = i + 1
            tash_buf: list[str] = []
            while k < n and _is_transparent(chars[k]):
                tash_buf.append(chars[k])
                k += 1
            if k < n and ord(chars[k]) in LAM_ALEF:
                iso, fin = LAM_ALEF[ord(chars[k])]
                prev_j = _prev_joins_next(chars, i)
                out.append(chr(fin if prev_j else iso))
                out.extend(tash_buf)
                i = k + 1
                continue
        f = FORMS.get(cp)
        if f is None:
            out.append(chars[i])
            i += 1
            continue
        prev_j = _prev_joins_next(chars, i)
        next_j = _next_joins_prev(chars, i)
        iso, fin, ini, med = f
        if prev_j and next_j and med is not None:
            out.append(chr(med))
        elif prev_j and fin is not None:
            out.append(chr(fin))
        elif next_j and ini is not None:
            out.append(chr(ini))
        else:
            out.append(chr(iso))
        i += 1
    return ''.join(out)


def _bidi_visual_line(line: str) -> str:
    """Convert one logical-order line containing Arabic into visual LTR order."""
    if not any(_is_arabic_char(c) for c in line):
        return line

    # Tokenize keeping tags/placeholders intact as atomic LTR tokens.
    parts = TAG_OR_PH_RE.split(line)
    # Strip invisible bidi formatting marks before reordering (0 A.D. renders them poorly or ignores).
    cleaned_tokens: list[tuple[str, str]] = []  # (kind, text) kind in {'tag', 'rtl', 'ltr', 'neutral'}

    for idx, part in enumerate(parts):
        if not part:
            continue
        if idx % 2 == 1:
            cleaned_tokens.append(('tag', part))
            continue
        # Remove ZWJ/ZWNJ/RLM/LRM? Keep ZWJ/ZWNJ out only after shaping? Actually remove RLM/LRM controls.
        part = re.sub(r'[\u200e\u200f\u202a-\u202e\u2066-\u2069]', '', part)
        # Shape Arabic runs within this segment (before splitting neutrals/LTR).
        shaped = shape_arabic_chars(part)
        # Split into runs of:
        #  - 'rtl': Arabic letters + attached tashkeel + Arabic punctuation (، ؛ ؟)
        #  - 'ltr': ASCII letters/digits/signs like +15%, 0.28.0, −20%, : inside times
        #  - 'neutral': spaces, punctuation, brackets
        i = 0
        while i < len(shaped):
            ch = shaped[i]
            cp = ord(ch)
            if _is_arabic_char(ch) or cp in TASHKEEL:
                j = i + 1
                while j < len(shaped) and (_is_arabic_char(shaped[j]) or ord(shaped[j]) in TASHKEEL):
                    j += 1
                # Strip Arabic punctuation? No, Arabic punctuation stays in RTL order!
                # Reverse characters inside RTL run, keeping tashkeel right after its base glyph?
                # Note: FreeType direct-glyph draws combining marks AFTER base; keep base+mark order.
                run = shaped[i:j]
                groups: list[str] = []
                for c in run:
                    if ord(c) in TASHKEEL and groups:
                        groups[-1] += c
                    else:
                        groups.append(c)
                cleaned_tokens.append(('rtl', ''.join(reversed(groups))))
                i = j
            elif ch.isascii() and ch.isalnum():
                j = i + 1
                # Keep compound LTR tokens together: numbers with ., :, /, %, +, -, −, × and Latin words
                while j < len(shaped):
                    c = shaped[j]
                    if c.isascii() and c.isalnum():
                        j += 1
                    elif c in '.-+−×/:%,' and j + 1 < len(shaped) and shaped[j + 1].isascii() and shaped[j + 1].isalnum():
                        j += 1
                    elif c in '%°' and j > i:
                        j += 1
                    elif c == '.' and any(x.isascii() and x.isalpha() for x in shaped[i:j]) and j >= i + 2 and shaped[j - 2] == '.':
                        j += 1
                    else:
                        break
                # Include leading sign (+/- / −) if directly attached
                start = i
                if cleaned_tokens and cleaned_tokens[-1][0] == 'neutral' and cleaned_tokens[-1][1] in ('+', '-', '−'):
                    sign = cleaned_tokens.pop()[1]
                    cleaned_tokens.append(('ltr', sign + shaped[start:j]))
                else:
                    cleaned_tokens.append(('ltr', shaped[start:j]))
                i = j
            else:
                cleaned_tokens.append(('neutral', ch))
                i += 1

    # Merge adjacent LTR tokens separated ONLY by a single space if both are Latin words or tag-free
    # (e.g., "0 A.D." or "Wildfire Games" or "Release 28" stays readable left-to-right!).
    merged: list[tuple[str, str]] = []
    i = 0
    while i < len(cleaned_tokens):
        k, t = cleaned_tokens[i]
        if k == 'ltr':
            buf = t
            j = i + 1
            while j + 1 < len(cleaned_tokens) and cleaned_tokens[j][0] == 'neutral' and cleaned_tokens[j][1] == ' ' and cleaned_tokens[j + 1][0] == 'ltr':
                # Only merge if the NEXT ltr token contains ASCII letters (so "100 غذاء 200 خشب" won't merge numbers wrongly)
                # Wait: "0 A.D." has '0' then 'A.D.'; merge if either current or next has ASCII letter.
                if any(c.isascii() and c.isalpha() for c in buf) or any(c.isascii() and c.isalpha() for c in cleaned_tokens[j + 1][1]):
                    buf += ' ' + cleaned_tokens[j + 1][1]
                    j += 2
                else:
                    break
            merged.append(('ltr', buf))
            i = j
        else:
            merged.append((k, t))
            i += 1

    # Keep GUI style tags wrapping their visual span properly:
    # Strategy: reverse the token list for RTL base direction, mirroring neutral brackets.
    # For matched [font=...] ... [/font] or [color=...] ... [/color] pairs, swap open/close
    # positions so open tag still comes BEFORE close tag in visual order!
    rev = list(reversed(merged))
    out_parts: list[str] = []
    # Track balanced tag pairs on the reversed list: when we see a closing tag [/x] first
    # (because it was reversed) and later see [x=...] we swap them cleanly.
    tags_pos = [(idx, t) for idx, (k, t) in enumerate(rev) if k == 'tag' and not t.startswith('[icon=')]
    stack: list[tuple[int, str]] = []
    swaps: list[tuple[int, int]] = []
    for idx, t in tags_pos:
        if t.startswith('[/'):
            name = t[2:-1].strip().lower()
            stack.append((idx, name))
        else:
            name = t[1:].split('=', 1)[0].split(' ', 1)[0].strip().lower()
            # Find matching closer on stack
            for si in range(len(stack) - 1, -1, -1):
                if stack[si][1] == name:
                    close_idx, _ = stack.pop(si)
                    swaps.append((close_idx, idx))
                    break
    for a, b in swaps:
        rev[a], rev[b] = rev[b], rev[a]

    for k, t in rev:
        if k == 'neutral':
            out_parts.append(MIRROR.get(t, t))
        else:
            out_parts.append(t)

    return ''.join(out_parts)


def _prewrap_arabic_line(line: str, max_len: int = 62) -> list[str]:
    """Wrap long plain Arabic prose before BiDi reversal so lines read top-to-bottom."""
    if len(line) <= 70 or not any(_is_arabic_char(c) for c in line):
        return [line]
    # Skip pre-wrap if line contains complex markup tags that could be split mid-span
    if '[' in line and ']' in line:
        return [line]
    words = line.split(' ')
    if len(words) < 4:
        return [line]
    wrapped: list[str] = []
    cur = ''
    for w in words:
        if not cur:
            cur = w
        elif len(cur) + 1 + len(w) <= max_len:
            cur += ' ' + w
        else:
            wrapped.append(cur)
            cur = w
    if cur:
        wrapped.append(cur)
    return wrapped


def shape_text_for_0ad(text: str) -> str:
    """Shape logical Arabic text into visual-order Presentation Forms B per line."""
    if not text or not any(_is_arabic_char(c) for c in text):
        return text
    out_lines: list[str] = []
    for ln in text.split('\n'):
        for wln in _prewrap_arabic_line(ln):
            out_lines.append(_bidi_visual_line(wln))
    return '\n'.join(out_lines)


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
    return (
        s.replace('\\', '\\\\')
        .replace('"', '\\"')
        .replace('\n', '\\n')
        .replace('\t', '\\t')
    )


def shape_po_file(src: pathlib.Path, dst: pathlib.Path) -> tuple[int, int]:
    """Read a logical-order .po file and write a shaped visual-order .po file."""
    text = src.read_text(encoding='utf-8')
    lines = text.splitlines(keepends=True)
    out: list[str] = []
    i = 0
    shaped_count = 0
    total_msgstr = 0
    ph_re = re.compile(r'%\([^)]+\)[sdif]|%[sd]|\{\d+\}')
    tag_re = re.compile(r'\[/?(?:font|color|icon|b|i|u)(?:=[^\]]*)?\]')
    ph_mismatches = 0

    while i < len(lines):
        line = lines[i]
        m = re.match(r'^(msgstr(?:\[\d+\])?\s+)"((?:[^"\\]|\\.)*)"(\r?\n?)$', line)
        if not m:
            out.append(line)
            i += 1
            continue
        prefix, first_str, eol = m.group(1), m.group(2), m.group(3)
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
        logical = _unesc(''.join(parts))
        total_msgstr += 1
        # Do NOT touch the PO header entry (it contains Plural-Forms metadata, no Arabic)
        if any(_is_arabic_char(c) for c in logical):
            visual = shape_text_for_0ad(logical)
            # Safety invariant: identical placeholders & identical tags!
            if sorted(ph_re.findall(logical)) != sorted(ph_re.findall(visual)):
                ph_mismatches += 1
                visual = logical  # fail safe rather than corrupt placeholders
            if sorted(tag_re.findall(logical)) != sorted(tag_re.findall(visual)):
                ph_mismatches += 1
                visual = logical
            else:
                shaped_count += 1
            # Emit cleanly (split on \n for readability in PO)
            if '\n' in visual:
                segs = visual.split('\n')
                out.append(f'{prefix}""\n')
                for si, seg in enumerate(segs):
                    nl = '\\n' if si < len(segs) - 1 else ''
                    out.append(f'"{_esc(seg)}{nl}"\n')
            else:
                out.append(f'{prefix}"{_esc(visual)}"{eol if eol else chr(10)}')
        else:
            out.extend(lines[i:j])
        i = j

    if ph_mismatches:
        raise RuntimeError(f'{src.name}: {ph_mismatches} placeholder/tag mismatch(es) during shaping!')
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(''.join(out), encoding='utf-8')
    return shaped_count, total_msgstr


if __name__ == '__main__':
    # Self-test + visual render verification PNG!
    samples = [
        "تاج الغبار — 0 A.D. الإصدار 28",
        "لا إله إلا الله — الاختيار، البناء، الهجوم",
        "يمكن تدريبه %(limit)s مرةً فقط.",
        "فاز %(players)s و%(lastPlayer)s (آخر اللاعبين الأحياء).",
        "[color=\"255 200 80\"]تاج الغبار[/color]: اضغط لبدء المعركة!",
        "العرب (الأنباط) — حماة طريق البخور",
        "معدل الإطارات: 60 FPS | المقياس: 1.15",
        "إصبع واحد للسحب، إصبعان للتكبير (380ms للضغط المطوّل).",
        "الموارد: غذاء 300، خشب 300، حجر 200، معدن 200",
        "المرحلة الأولى: القرية\nالمرحلة الثانية: البلدة\nالمرحلة الثالثة: المدينة",
    ]
    print("=== SHAPING SELF-TEST ===")
    for s in samples:
        v = shape_text_for_0ad(s)
        print("LOG:", repr(s))
        print("VIS:", repr(v))
        print()
    if '--render' in sys.argv:
        from PIL import Image, ImageDraw, ImageFont
        out_png = sys.argv[sys.argv.index('--render') + 1]
        img = Image.new('RGB', (1200, 680), (15, 22, 34))
        d = ImageDraw.Draw(img)
        f_reg = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 28)
        f_bold = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 32)
        d.text((40, 20), "0 A.D. DejaVuSans Visual Arabic Shaping Check (direct LTR draw)", fill=(237, 189, 104), font=f_bold)
        y = 78
        for s in samples:
            vis = shape_text_for_0ad(s)
            for ln in vis.split('\n'):
                d.text((40, y), ln, fill=(245, 240, 225), font=f_reg)
                y += 44
            y += 10
        img.save(out_png)
        print("Saved visual check:", out_png)
