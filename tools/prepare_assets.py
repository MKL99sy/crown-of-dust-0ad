#!/usr/bin/env python3
"""Prepare Crown of Dust branding art, Arabic launcher resources, and Arabic TTF fonts."""
import pathlib
import shutil
from PIL import Image, ImageDraw

ROOT = pathlib.Path('/home/antigravity/crown-of-dust')
ART = pathlib.Path('/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/368048eb-9bc3-4b40-a66b-798bdca3b862')

ICON_SRC = ART / 'cod_icon_1798676541094.jpg'
BG_SRC = ART / 'cod_background_1798676537287.jpg'
EMBLEM_SRC = ART / 'cod_arab_emblem_1798676544160.jpg'

def make_rounded_icon(src: pathlib.Path, dst: pathlib.Path, size: int = 192, radius: int = 38):
    dst.parent.mkdir(parents=True, exist_ok=True)
    im = Image.open(src).convert('RGBA').resize((size, size), Image.Resampling.LANCZOS)
    mask = Image.new('L', (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size - 1, size - 1), radius=radius, fill=255)
    im.putalpha(mask)
    im.save(dst, format='PNG', optimize=True)
    print('Wrote icon:', dst, dst.stat().st_size, 'bytes')

def make_background(src: pathlib.Path, dst: pathlib.Path, size=(1280, 720)):
    dst.parent.mkdir(parents=True, exist_ok=True)
    im = Image.open(src).convert('RGB').resize(size, Image.Resampling.LANCZOS)
    # Subtle dark gradient on left side for crisp Arabic main-menu panel contrast
    overlay = Image.new('RGBA', size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    for x in range(int(size[0] * 0.42)):
        alpha = int(125 * (1.0 - x / (size[0] * 0.42)) ** 1.4)
        draw.line([(x, 0), (x, size[1])], fill=(8, 12, 20, alpha))
    comp = Image.alpha_composite(im.convert('RGBA'), overlay).convert('RGB')
    comp.save(dst, format='PNG', optimize=True)
    print('Wrote bg:', dst, dst.stat().st_size, 'bytes')

def make_circular_emblem(src: pathlib.Path, dst: pathlib.Path, size: int = 256):
    dst.parent.mkdir(parents=True, exist_ok=True)
    im = Image.open(src).convert('RGBA')
    w, h = im.size
    # Crop tightly around the bronze shield ring (~10% margin on the square generated image)
    pad = int(min(w, h) * 0.09)
    im = im.crop((pad, pad, w - pad, h - pad)).resize((size, size), Image.Resampling.LANCZOS)
    mask = Image.new('L', (size, size), 0)
    ImageDraw.Draw(mask).ellipse((2, 2, size - 3, size - 3), fill=255)
    im.putalpha(mask)
    im.save(dst, format='PNG', optimize=True)
    print('Wrote emblem:', dst, dst.stat().st_size, 'bytes')

def write_android_res():
    res_dir = ROOT / 'android_res'
    (res_dir / 'values').mkdir(parents=True, exist_ok=True)
    (res_dir / 'drawable').mkdir(parents=True, exist_ok=True)

    # Exact same 19 string names & 1 style name so aapt2 keeps identical 0x7f01/0x7f02/0x7f03 IDs!
    strings_xml = '''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="about">حول تاج الغبار</string>
    <string name="about_message">تاج الغبار — Crown of Dust (0 A.D. الإصدار العربي للهاتف)\\n0.28.0 · Android.5\\n\\nاللعبة الأصلية والرسومات والصوتيات من Wildfire Games والمساهمين (GPL-2.0-or-later / CC BY-SA 3.0).\\n\\nبورت أندرويد المجتمعي غير الرسمي: rfsoftware.it\\n\\nتعديل تاج الغبار: تعريب كامل + واجهة لمس + حضارة العرب (الأنباط) + هوية بصرية مخصصة.\\n\\nتتطلب التهيئة الأولى نحو 2.1 GB مساحة حرة إضافية.</string>
    <string name="app_name">تاج الغبار</string>
    <string name="checking">جارٍ التحقق من بيانات اللعبة…</string>
    <string name="controls">دليل التحكم باللمس</string>
    <string name="controls_message">سحب بإصبع واحد — تحريك الكاميرا.\\n\\nنقر بإصبع واحد على وحداتك أو مبانيك — تحديد وإظهار قائمة الأوامر. النقر على الأرض أو العدو أو مورد يصدر أمرًا حسب السياق.\\n\\nنقر سريع بإصبعين معًا — إلغاء التحديد بالكامل (أو إلغاء وضع البناء).\\n\\nنقر مزدوج بإصبع واحد على وحدة — تحديد كل الوحدات المماثلة الظاهرة على الشاشة.\\n\\nضغط مطوّل (~0.38 ثانية) ثم سحب — رسم صندوق تحديد لاختيار عدة وحدات.\\n\\nضغط مطوّل ثم إفلات على وحدة — تحديد إجباري.\\n\\nتدوير بإصبعين — تدوير الكاميرا.\\n\\nقرص بإصبعين — تكبير أو تصغير.\\n\\nوضع البناء — اسحب لتحريك المعاينة، وانقر نقرًا مزدوجًا للتأكيد (وكذلك لبداية ونهاية السور).\\n\\nزر الرجوع في أندرويد — القائمة أو إلغاء.\\n\\nاحفظ مباراتك من القائمة قبل الخروج.</string>
    <string name="controls_title">التحكم باللمس</string>
    <string name="launcher_eyebrow">استراتيجية الحضارات التاريخية</string>
    <string name="launcher_subtitle">Crown of Dust · 0 A.D. R28</string>
    <string name="launcher_tagline">ابنِ حضارتك. قُد جيوشك. اصنع التاريخ.</string>
    <string name="launcher_title">تاج الغبار</string>
    <string name="launcher_version">0.28.0 · Boiorix · العربية</string>
    <string name="play">ابدأ اللعب</string>
    <string name="preparation_error">فشلت التهيئة: %1$s</string>
    <string name="preparing">جارٍ تهيئة بيانات اللعبة…</string>
    <string name="progress">جارٍ تهيئة البيانات… %1$d%%</string>
    <string name="ready">جاهز للعب</string>
    <string name="retry">أعد المحاولة</string>
    <string name="understood">فهمت</string>
</resources>
'''
    styles_xml = '''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="LauncherTheme" parent="@android:style/Theme.Material.NoActionBar.Fullscreen">
        <item name="android:windowBackground">#ff0b121c</item>
        <item name="android:windowFullscreen">true</item>
        <item name="android:typeface">sans</item>
        <item name="android:colorAccent">#ffedbd68</item>
        <item name="android:statusBarColor">#ff0b121c</item>
        <item name="android:navigationBarColor">#ff0b121c</item>
        <item name="android:windowLightStatusBar">false</item>
        <item name="android:windowLightNavigationBar">false</item>
    </style>
</resources>
'''
    (res_dir / 'values' / 'strings.xml').write_text(strings_xml, encoding='utf-8')
    (res_dir / 'values' / 'styles.xml').write_text(styles_xml, encoding='utf-8')
    print('Wrote Arabic Android launcher strings.xml and styles.xml')

def stage_fonts():
    fdir = ROOT / 'mod_zip_overlay' / 'fonts'
    fdir.mkdir(parents=True, exist_ok=True)
    for src in [
        '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
        '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
    ]:
        dst = fdir / pathlib.Path(src).name
        shutil.copyfile(src, dst)
        print('Staged Arabic TTF font:', dst, dst.stat().st_size, 'bytes')

if __name__ == '__main__':
    make_rounded_icon(ICON_SRC, ROOT / 'android_res' / 'drawable' / 'icon.png', 192, 38)
    make_background(BG_SRC, ROOT / 'mod' / 'crown-of-dust' / 'art' / 'textures' / 'ui' / 'pregame' / 'backgrounds' / 'cod_background.png', (1280, 720))
    make_circular_emblem(EMBLEM_SRC, ROOT / 'mod' / 'crown-of-dust' / 'art' / 'textures' / 'ui' / 'session' / 'portraits' / 'emblems' / 'emblem_arab.png', 256)
    write_android_res()
    stage_fonts()
