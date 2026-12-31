import re

def _unesc(s):
    out, i = '', 0
    while i < len(s):
        if s[i] == '\\' and i + 1 < len(s):
            out += {'n': '\n', 't': '\t', '"': '"', '\\': '\\'}.get(s[i+1], s[i+1])
            i += 2
        else:
            out += s[i]; i += 1
    return out

def entries(text):
    return re.split(r'\n\s*\n', text.strip())

def _field(block, name):
    m = re.search(rf'^{name}\s+"((?:[^"\\]|\\.)*)"\s*$', block, re.M)
    if not m: return None
    parts = [m.group(1)]
    for line in block[m.end():].lstrip('\n').splitlines():
        lm = re.match(r'^\s*"((?:[^"\\]|\\.)*)"\s*$', line)
        if lm: parts.append(lm.group(1))
        else: break
    return _unesc(''.join(parts))

def msgid(block): return _field(block, 'msgid')
def msgctxt(block): return _field(block, 'msgctxt')

def msgstrs(block):
    """All msgstr values (one per plural form), continuations joined."""
    vals = []
    for m in re.finditer(r'^msgstr(?:\[\d+\])?\s+"((?:[^"\\]|\\.)*)"'
                         r'((?:\n\s*"(?:[^"\\]|\\.)*")*)', block, re.M):
        cont = ''.join(re.findall(r'"((?:[^"\\]|\\.)*)"', m.group(2)))
        vals.append(_unesc(m.group(1) + cont))
    return vals

def parse(path):
    text = open(path, encoding='utf-8', errors='replace').read()
    total = translated = fuzzy = 0; un = []
    for e in entries(text):
        mid = msgid(e)
        if mid is None or mid == '': continue
        total += 1
        is_fuzzy = '#, fuzzy' in e
        if is_fuzzy: fuzzy += 1
        vals = msgstrs(e)
        # Arabic plurals are complete only with all 6 forms filled.
        complete = bool(vals) and all(v.strip() for v in vals)
        if 'msgid_plural' in e and len(vals) < 6:
            complete = False
        if complete and not is_fuzzy: translated += 1
        else: un.append(mid)
    return total, translated, fuzzy, un
