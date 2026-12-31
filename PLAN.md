# Crown of Dust — تاج الغبار: خطة مشروع تعديل 0 A.D. الحقيقي

تاريخ البدء: 2026-12-30. الهدف بطلب المستخدم: تعديل لعبة 0 A.D. نفسها (لا بناء لعبة من الصفر)،
أولًا تعريبها، ثانيًا تشغيلها على الموبايل بتوافقية عالية وباللمس.

## الأساس (مُتحقق منه)
- 0 A.D. Release 28 (Boiorix) من Wildfire Games. الكود GPL-2.0-or-later، الفن/الصوت CC BY-SA 3.0.
- بورت أندرويد غير رسمي 0.28.0-android.5 (rfsoftware.it على itch.io): ARM64، أندرويد 10+،
  لمس: tap للاختيار/الأمر، سحب للكاميرا، قرص للزوم، إصبعان للتدوير، نقر مزدوج لاختيار النوع،
  ضغط مطوّل+سحب لصندوق التحديد، نقر بإصبعين لإلغاء الاختيار، تأكيد بناء بنقر مزدوج.
- نُزّل: المصدر المقابل 338MB (sha256 b0c9aad3…) وبيانات اللعبة 1.35GB (sha256 e844b30a…).
  المصدر يحوي محرك 0.28.0 كاملًا + طبقة أندرويد (Java/SDL/native touch) + باتشات + تبعيات مثبّتة.
- العربية في إصدار 28: لا ملفات ar.*.po مشحونة إطلاقًا (0% في البيانات)، رغم ترجمة Transifex الجزئية.
  مجموع نصوص public: 6,819 + engine: 48 + mod-selector: 109.

## بيئة البناء (مُثبتة هنا)
- قرص: 149GB متاح عند البدء. RAM: 7.8GB إجمالي (متاح فعلي قليل)، 4 أنوية.
- ثُبّت من أرشيفات رسمية: Temurin JDK 17، Gradle 8.9، Android SDK platform 36 + build-tools 36.0.0
  + platform-tools، NDK r27c (27.2.12479018)، CMake 3.31.6، Ninja 1.12.1، Rust 1.84.1.
  ملاحظة: sdkmanager فشل عبر بروكسي البيئة (مصادقة النفق)، فاستُخدمت روابط dl.google.com المباشرة.
  Gradle يحتاج تنزيل AGP 8.7.3 من google()/mavenCentral() — يُختبر عند مرحلة APK مع إعدادات بروكسي.
- البناء: build-all.sh = fetch-deps → build-deps → build-spidermonkey → build-engine → pack-data → build-apk.
  JOBS=3. التقدير: ساعات على 4 أنوية؛ الربط قد يضغط RAM.

## المراحل
1. [جارية] بناء الأساس كما هو وإثبات APK يعمل (بدون تعديلاتنا أولًا عدا لمسات صغيرة).
2. [جارية] التعريب: engine 100% (48/48)، mod-selector ~100% (109)، gui-ingame 100% (391)،
   gui-gamesetup وgui-other قيد الإكمال. الافتراضي locale=ar. خط FreeSans يغطي العربية؛ ICU للتشكيل/الاتجاه.
   لاحقًا: civilizations/templates/technologies/maps/tutorials (نحو 4,500 نص).
3. [جارية] اللمس: أزرار أوامر 38→46px في لوحات الاختيار، rowLength 10→8، شريط علوي أطول،
   gui.scale بحد أدنى 1.15، ضغط مطوّل 420→380ms. لاحقًا: أزرار هجوم-تحرك/إيقاف/تشكيلات أكبر،
   اختبار على POCO X7 Pro الحقيقي (لا محاكي هنا).
4. حقن التعديلات: apply_overlay.py يدمج mod/crown-of-dust + ar .po داخل public.zip/mod.zip
   (من النسخ .orig) وar.engine.po في l10n المحرك، قبل pack-data.
5. APK موقّع بمفتاح محلي + verify-apk.py + تثبيت/تجربة على هاتف المستخدم، إصلاح أعطال.
6. هوية Crown of Dust: اسم/أيقونة/شاشة بداية/حضارة عربية موسّعة، مع نسب Wildfire Games والتراخيص.

## مخاطر
- زمن بناء طويل وRAM عند ربط SpiderMonkey/المحرك.
- Gradle/AGP عبر البروكسي؛ تراخيص SDK غير مقبولة عبر sdkmanager (روابط مباشرة).
- تشكيل العربية واتجاه RTL في واجهة 0 A.D. يحتاج تحققًا بصريًا على الجهاز.
- حجم APK ~1.95GB ومساحة تثبيت ~6GB على الهاتف.
- البورت تجريبي أصلًا ولم يُختبر على هاتف فيزيائي من صانعه.

## ملفات مفتاحية
- downloads/ الأرشيفان الأصليان + dl_itch.sh
- 0ad-0.28.0-android.5-source/ طبقة البورت وBUILD.md
- upstream/0ad-0.28.0/ مصدر المحرك؛ upstream/0ad-0.28.0-data/ بيانات اللعبة
- l10n-ar/ قواميس وملفات ar .po وأدوات po_lib/apply_translations/po_stats
- mod/crown-of-dust/ overlay الواجهة اللمسية؛ apply_overlay.py
- toolchain/ كل أدوات البناء؛ build-env.sh, run-build.sh, build.log

## تحديث 2026-12-31 01:46 +03 — إنجاز فعلي
- التعريب اكتمل 100%: كل ملفات ar .po (engine 48 + mod-selector 109 + public 6,819 = 6,976 نصًا)
  بمراجعة دقيقة ومسرد موحّد (l10n-ar/GLOSSARY.md) وجمع عربي سداسي وتحقق آلي من placeholders.
  قبل: 0% مشحونة في إصدار 28. بعد: 100%.
- البناء نجح: التبعيات 15 + SpiderMonkey 128 + محرك pyrogenesis ARM64 (509 وحدات) + pack-data.
  إصلاحات بيئة: HOST_CC/CXX، rust-std أندرويد، cbindgen، m4.
- Gradle daemon لا يعمل في هذه البيئة (Java loopback socket يعلّق)، فبُني APK يدويًا
  (build-apk-manual.sh: aapt2 + javac + d8 + zipalign -P 16 + apksigner v3) ونجح التحقق.
- APK: 0ad-0.28.0-android-arm64.apk نحو 1.9GB، موقّع بمفتاح محلي، locale=ar افتراضيًا،
  أزرار لمس أكبر وgui.scale≥1.15 وضغط مطوّل 380ms.
- لم يُختبر بعد على هاتف فيزيائي: التثبيت، تشكيل العربية/RTL بصريًا، الأداء على POCO X7 Pro.
  الخطوة التالية: تثبيت على هاتف المستخدم (نحو 6GB حرة)، لقطات، إصلاح ما يظهر،
  ثم هوية Crown of Dust وحضارة عربية موسّعة.
