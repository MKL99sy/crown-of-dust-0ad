#!/usr/bin/env python3
"""Apply a JSON {msgid: msgstr} dict to a .po/.pot, writing a new .po.
Handles msgctxt and plurals (dict value may be a list; all forms are written,
expanding msgstr[0..n-1] beyond the template's two forms). Preserves
comments/order. Sets the Arabic 6-form Plural-Forms header."""
import json, re, sys

PLURAL_FORMS = ("nplurals=6; plural=(n==0 ? 0 : n==1 ? 1 : n==2 ? 2 : "
                "n%100>=3 && n%100<=10 ? 3 : n%100>=11 ? 4 : 5);")

def esc(s):
    return (s.replace('\\', '\\\\').replace('"', '\\"')
             .replace('\n', '\\n').replace('\t', '\\t'))

def unesc(s):
    out, i = '', 0
    while i < len(s):
        if s[i] == '\\' and i + 1 < len(s):
            out += {'n': '\n', 't': '\t', '"': '"', '\\': '\\'}.get(s[i+1], s[i+1])
            i += 2
        else:
            out += s[i]; i += 1
    return out

def parse_entries(text):
    return re.split(r'\n\s*\n', text.strip())

def get_msgid(block):
    m = re.search(r'^msgid\s+"((?:[^"\\]|\\.)*)"\s*$', block, re.M)
    if not m:
        return None
    parts = [m.group(1)]
    for line in block[m.end():].lstrip('\n').splitlines():
        lm = re.match(r'^\s*"((?:[^"\\]|\\.)*)"\s*$', line)
        if lm:
            parts.append(lm.group(1))
        else:
            break
    return unesc(''.join(parts))

def main(src, dict_path, dst, lang='ar'):
    trans = json.load(open(dict_path, encoding='utf-8'))
    text = open(src, encoding='utf-8').read()
    out, applied = [], 0
    for block in parse_entries(text):
        msgid = get_msgid(block)
        if msgid is None:
            out.append(block); continue
        if msgid == '':
            block = re.sub(r'"Language: [^\\]*\\n"', lambda m: f'"Language: {lang}\\n"', block)
            if 'Language:' not in block:
                block = block.replace('"Content-Type:', f'"Language: {lang}\\n"\n"Content-Type:')
            if 'Plural-Forms:' in block:
                block = re.sub(r'"Plural-Forms: [^\\]*\\n"',
                               lambda m: f'"Plural-Forms: {PLURAL_FORMS}\\n"', block)
            else:
                block = block.replace('"MIME-Version:',
                                      f'"Plural-Forms: {PLURAL_FORMS}\\n"\n"MIME-Version:')
            block = re.sub(r'"Last-Translator: [^\\]*\\n"',
                           lambda m: '"Last-Translator: Crown of Dust project\\n"', block)
            block = re.sub(r'"Language-Team: [^\\]*\\n"',
                           lambda m: '"Language-Team: Arabic (Crown of Dust)\\n"', block)
            out.append(block); continue
        if msgid in trans and trans[msgid]:
            val = trans[msgid]
            block = re.sub(r'^#, fuzzy\n', '', block, flags=re.M)
            block = re.sub(r'^(#,.*), fuzzy', r'\1', block, flags=re.M)
            is_plural = 'msgid_plural' in block
            # drop all existing msgstr lines and their continuations
            block = re.sub(r'^msgstr(?:\[\d+\])?\s+"(?:[^"\\]|\\.)*"(?:\n\s*"(?:[^"\\]|\\.)*")*\n?',
                           '', block, flags=re.M).rstrip('\n')
            if is_plural:
                forms = val if isinstance(val, list) else [val]
                block += '\n' + '\n'.join(
                    f'msgstr[{i}] "{esc(v)}"' for i, v in enumerate(forms))
            else:
                if isinstance(val, list):
                    val = val[0]
                block += f'\nmsgstr "{esc(val)}"'
            applied += 1
        out.append(block)
    open(dst, 'w', encoding='utf-8').write('\n\n'.join(out) + '\n')
    print(f'{dst}: applied {applied} translations')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3])
