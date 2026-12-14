# ربط طلبات ÉLORA بـ Google Sheets

1. أنشئ جدول Google Sheets جديداً (مثلاً: «طلبات ÉLORA»).
2. من القائمة: **Extensions → Apps Script**، احذف المحتوى والصق محتوى الملف `apps-script.gs`، ثم احفظ.
3. **Deploy → New deployment** → النوع **Web app**:
   - Execute as: **Me**
   - Who has access: **Anyone**
   ثم Deploy ووافق على الصلاحيات.
4. انسخ رابط الـ Web app (ينتهي بـ `/exec`).
5. افتح `elora/index.html` وضع الرابط في السطر:
   `sheetUrl: "https://script.google.com/macros/s/XXXX/exec",`
6. احفظ وادفع التعديل. كل طلب سيظهر كسطر جديد في ورقة **Orders** (التاريخ، الاسم، الهاتف، المدينة، العنوان، المنتجات، الكمية، المجموع، ملاحظة، الحالة).

ما دام `sheetUrl` فارغاً، يُرسَل الطلب عبر واتساب إلى 0618439834 تلقائياً.
