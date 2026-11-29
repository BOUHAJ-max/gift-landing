# BOUHAJ TECH — دليل المشروع / Project rules

موقع ثابت على GitHub Pages (go.bouhaj.com). قواعد ثابتة طلبها صاحب الموقع (محمد بوهاج):

## قواعد المحتوى / Content rules
- **ثلاث لغات دائماً:** كل مقال أو صفحة دورة أو محتوى تعليمي يجب أن يكون بالعربية والإنجليزية والفرنسية.
  الترجمة تتم عبر `/i18n.js` الذي يجلب `/i18n/<page-key>.json` (صفوف `[ar, en, fr]`) ويضيف مبدّل لغة تلقائياً.
  `i18n.js` يتخطّى `<pre>`/`<code>`/`[data-no-i18n]`، فالكود لا يُترجَم.
- **SVG دائماً:** استخدم أيقونات SVG مضمّنة (inline) للرموز والرسومات — لا إيموجي ولا صور نقطية للأيقونات.
- **كتل الكود:** ملوّنة (syntax highlighting) وقابلة للنسخ بزر + زر تنزيل. التلوين يتم وقت البناء
  (Pygments) لا عبر CDN وقت التشغيل، حتى تظهر الألوان دائماً وبلا اعتماد خارجي.

## الروايات والكتب / Novels & books
- لكل كتاب: صفحة هبوط مثل `/marudai/` و`/beyond-the-body/`، عيّنة مجانية (~10%) بثلاث لغات،
  وبقية الفصول مقفلة تقود إلى Amazon. مبنية عبر `tools/<book>/build.py` + `book.json`/`titles.json`.
- قارئ الروايات: `reader/` (Bouhaj Reader). الكتب تُضاف في `tools/reader/build_library.py` → `reader/library.json`.

## سير العمل / Workflow
- طوّر على فرع `claude/site-and-map-ww8rfh`؛ النشر إلى `main` عبر دفع `publish:main` (لإبقاء نص الروايات الكامل خارج تاريخ main).
- أعِد بناء الخريطة بعد تغيّر الصفحات: `python3 tools/build_sitemap.py`.
- لا تضع أسراراً في المستودع. AdSense: `ca-pub-5006130101466731`.
