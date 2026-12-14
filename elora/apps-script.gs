/**
 * ÉLORA — receive landing-page orders into Google Sheets.
 * Paste into Extensions > Apps Script of your sheet, then Deploy > New deployment > Web app
 * (Execute as: Me, Who has access: Anyone). Copy the /exec URL into CONFIG.sheetUrl in elora/index.html.
 */
const SHEET_NAME = 'Orders';
const HEADERS = ['التاريخ', 'الاسم', 'الهاتف', 'المدينة', 'العنوان', 'المنتجات', 'الكمية', 'المجموع (درهم)', 'العرض', 'ملاحظة', 'الحالة', 'الصفحة'];

function doPost(e) {
  const lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    const d = JSON.parse(e.postData.contents || '{}');
    if (!d.name || !d.phone) return out({ ok: false, error: 'missing fields' });
    const ss = SpreadsheetApp.getActiveSpreadsheet();
    let sh = ss.getSheetByName(SHEET_NAME);
    if (!sh) { sh = ss.insertSheet(SHEET_NAME); sh.appendRow(HEADERS); sh.setFrozenRows(1); sh.setRightToLeft(true); }
    const clean = v => String(v == null ? '' : v).replace(/^[=+\-@]/, "'$&").slice(0, 500); // block formula injection
    sh.appendRow([new Date(), clean(d.name), "'" + clean(d.phone), clean(d.city), clean(d.address), clean(d.items),
                  Number(d.quantity) || 0, Number(d.total) || 0, clean(d.offer), clean(d.note), 'جديد', clean(d.page)]);
    return out({ ok: true });
  } catch (err) {
    return out({ ok: false, error: String(err) });
  } finally {
    lock.releaseLock();
  }
}

function doGet() { return out({ ok: true, service: 'ELORA orders' }); }
function out(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }
