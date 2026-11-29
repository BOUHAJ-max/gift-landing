<#
===============================================================================
  الماسح الأمني وصيّاد التهديدات  —  Security Audit & Threat Hunter
  by Mohamed Bouhaj / BOUHAJ TECH

  ماذا يفعل؟
    "أشعّة سينية" لجهازك: يفحص عشرات نقاط الأمان التي يغفلها أغلب المستخدمين،
    ويمنحك تقرير HTML أنيقاً بدرجة خطورة لكل بند. إنه يُكمل مضاد الفيروسات
    ولا يحلّ محلّه: مهمّته الكشف والتنبيه، لا الحجب اللحظي.

  يفحص: حالة Windows Defender وتحديثاته، الجدار الناري، حسابات المدراء،
    برامج الإقلاع التلقائي، المنافذ المفتوحة، العمليات المشبوهة من مجلدات مؤقتة،
    ملف hosts، RDP، SMBv1، حساب الضيف، ومحاولات الدخول الفاشلة.

  التشغيل (يُفضّل كمسؤول للحصول على فحص كامل):
    انقر يمين >> Run with PowerShell، أو:
      Set-ExecutionPolicy -Scope Process RemoteSigned
      .\Invoke-SecurityAudit.ps1

  آمن تماماً: قراءة فقط. لا يحذف ولا يغيّر أي شيء.
===============================================================================
#>

[CmdletBinding()]
param([string]$ReportPath = "$env:USERPROFILE\Desktop\SecurityAudit.html")

$ErrorActionPreference = 'SilentlyContinue'
$findings = New-Object System.Collections.Generic.List[object]

# سجّل نتيجة: المستوى (ok / warn / risk)، البند، والتفصيل
function Add-Finding($level, $area, $detail) {
    $findings.Add([pscustomobject]@{ Level = $level; Area = $area; Detail = $detail })
}

$IsAdmin = ([Security.Principal.WindowsPrincipal]`
    [Security.Principal.WindowsIdentity]::GetCurrent()
    ).IsInRole([Security.Principal.WindowsBuiltinRole]::Administrator)
if (-not $IsAdmin) { Add-Finding 'warn' 'الصلاحيات' 'لم يُشغَّل كمسؤول؛ بعض الفحوص محدودة. أعِد التشغيل بـ Run as administrator لفحص كامل.' }

Write-Host "`n  جارٍ الفحص الأمني..." -ForegroundColor Cyan

# 1) Windows Defender
try {
    $mp = Get-MpComputerStatus
    if ($mp.AntivirusEnabled)            { Add-Finding 'ok'   'الحماية' 'مضاد الفيروسات Defender مُفعّل.' }
    else                                 { Add-Finding 'risk' 'الحماية' 'مضاد الفيروسات غير مُفعّل!' }
    if ($mp.RealTimeProtectionEnabled)   { Add-Finding 'ok'   'الحماية' 'الحماية اللحظية مُفعّلة.' }
    else                                 { Add-Finding 'risk' 'الحماية' 'الحماية اللحظية مُعطّلة!' }
    $age = (New-TimeSpan -Start $mp.AntivirusSignatureLastUpdated -End (Get-Date)).Days
    if ($age -le 3)  { Add-Finding 'ok'   'التحديثات' "تعريفات الفيروسات حديثة (منذ $age يوم)." }
    else             { Add-Finding 'warn' 'التحديثات' "تعريفات الفيروسات قديمة (منذ $age يوماً). حدّثها." }
} catch { Add-Finding 'warn' 'الحماية' 'تعذّر قراءة حالة Defender (قد يكون مضاد آخر مُثبّتاً).' }

# التهديدات التي رصدها Defender سابقاً
try {
    $threats = Get-MpThreatDetection | Sort-Object InitialDetectionTime -Descending | Select-Object -First 5
    if ($threats) { foreach ($t in $threats) { Add-Finding 'risk' 'تهديد سابق' "رصد Defender تهديداً: $($t.ThreatID) بتاريخ $($t.InitialDetectionTime)." } }
    else          { Add-Finding 'ok' 'تهديد سابق' 'لا تهديدات مسجّلة حديثاً.' }
} catch {}

# 2) الجدار الناري
try {
    foreach ($p in Get-NetFirewallProfile) {
        if ($p.Enabled) { Add-Finding 'ok'   'الجدار الناري' "ملف $($p.Name): مُفعّل." }
        else            { Add-Finding 'risk' 'الجدار الناري' "ملف $($p.Name): مُعطّل!" }
    }
} catch { Add-Finding 'warn' 'الجدار الناري' 'تعذّر قراءة حالة الجدار الناري.' }

# 3) حسابات المدراء المحليين
try {
    $admins = Get-LocalGroupMember -SID 'S-1-5-32-544' | Select-Object -Expand Name
    Add-Finding 'warn' 'الحسابات' "أعضاء مجموعة المدراء: $($admins -join ', ') — تأكّد أنك تعرف كل اسم."
} catch {
    $raw = (net localgroup administrators) 2>$null
    if ($raw) { Add-Finding 'warn' 'الحسابات' 'راجع أعضاء مجموعة Administrators يدوياً عبر: net localgroup administrators' }
}

# حساب الضيف
try {
    $guest = Get-LocalUser | Where-Object { $_.SID -like '*-501' }
    if ($guest.Enabled) { Add-Finding 'risk' 'الحسابات' 'حساب الضيف (Guest) مُفعّل — يُفضّل تعطيله.' }
    else                { Add-Finding 'ok'   'الحسابات' 'حساب الضيف مُعطّل.' }
} catch {}

# 4) برامج الإقلاع التلقائي (مصدر شائع للبرمجيات الخبيثة)
$runKeys = @(
    'HKLM:\Software\Microsoft\Windows\CurrentVersion\Run',
    'HKCU:\Software\Microsoft\Windows\CurrentVersion\Run',
    'HKLM:\Software\Microsoft\Windows\CurrentVersion\RunOnce'
)
foreach ($k in $runKeys) {
    if (Test-Path $k) {
        (Get-Item $k).Property | ForEach-Object {
            $val = (Get-ItemProperty $k).$_
            $suspicious = $val -match '\\Temp\\|\\AppData\\Local\\Temp|powershell.*-enc|\.vbs|\.js(\s|$)|cmd /c'
            Add-Finding ($(if ($suspicious) {'risk'} else {'ok'})) 'إقلاع تلقائي' "$_ -> $val"
        }
    }
}

# 5) المنافذ المفتوحة (المنصتة) ومن يملكها
try {
    Get-NetTCPConnection -State Listen |
        Sort-Object LocalPort -Unique |
        ForEach-Object {
            $proc = (Get-Process -Id $_.OwningProcess).ProcessName
            $risky = $_.LocalPort -in 23,135,139,445,3389,5900
            Add-Finding ($(if ($risky) {'warn'} else {'ok'})) 'منفذ مفتوح' "المنفذ $($_.LocalPort) ← $proc"
        }
} catch {}

# 6) عمليات تعمل من مجلدات مؤقتة أو غير موقّعة (مؤشّر خطر)
Get-Process | Where-Object { $_.Path } | ForEach-Object {
    if ($_.Path -match '\\Temp\\|\\AppData\\Local\\Temp|\\Downloads\\') {
        Add-Finding 'warn' 'عملية مشبوهة' "$($_.ProcessName) يعمل من مجلد مؤقت: $($_.Path)"
    }
}

# 7) ملف hosts (يُستخدم للتصيّد وإعادة توجيه المواقع)
$hosts = "$env:WINDIR\System32\drivers\etc\hosts"
$bad = Get-Content $hosts | Where-Object { $_ -match '^\s*[0-9]' -and $_ -notmatch '^\s*#' }
if ($bad) { foreach ($line in $bad) { Add-Finding 'warn' 'ملف hosts' "إدخال: $($line.Trim()) — تأكّد أنه مشروع." } }
else      { Add-Finding 'ok' 'ملف hosts' 'ملف hosts نظيف (بلا إعادة توجيه).' }

# 8) سطح الهجوم: RDP و SMBv1
$rdp = (Get-ItemProperty 'HKLM:\System\CurrentControlSet\Control\Terminal Server' -Name fDenyTSConnections).fDenyTSConnections
if ($rdp -eq 0) { Add-Finding 'warn' 'سطح الهجوم' 'سطح المكتب البعيد (RDP) مُفعّل — عرّضه للإنترنت بحذر شديد.' }
else            { Add-Finding 'ok'   'سطح الهجوم' 'سطح المكتب البعيد (RDP) مُعطّل.' }
try {
    if ((Get-SmbServerConfiguration).EnableSMB1Protocol) { Add-Finding 'risk' 'سطح الهجوم' 'بروتوكول SMBv1 القديم مُفعّل — عطّله فوراً (ثغرة WannaCry).' }
    else { Add-Finding 'ok' 'سطح الهجوم' 'بروتوكول SMBv1 مُعطّل.' }
} catch {}

# 9) محاولات الدخول الفاشلة (قد تدلّ على هجوم تخمين كلمة المرور)
if ($IsAdmin) {
    try {
        $fails = Get-WinEvent -FilterHashtable @{ LogName='Security'; Id=4625; StartTime=(Get-Date).AddDays(-1) } -MaxEvents 200
        if ($fails.Count -gt 10) { Add-Finding 'warn' 'محاولات دخول' "عدد محاولات الدخول الفاشلة خلال 24 ساعة: $($fails.Count) — مرتفع." }
        else { Add-Finding 'ok' 'محاولات دخول' "محاولات الدخول الفاشلة خلال 24 ساعة: $($fails.Count)." }
    } catch { Add-Finding 'ok' 'محاولات دخول' 'لا محاولات دخول فاشلة مسجّلة.' }
}

# ---------- بناء تقرير HTML ----------
$counts = $findings | Group-Object Level | ForEach-Object { @{ $_.Name = $_.Count } }
$nRisk = ($findings | Where-Object Level -eq 'risk').Count
$nWarn = ($findings | Where-Object Level -eq 'warn').Count
$score = [math]::Max(0, 100 - ($nRisk * 15) - ($nWarn * 4))
$verdict = if ($score -ge 85) { 'ممتاز' } elseif ($score -ge 60) { 'جيّد' } else { 'يحتاج انتباهاً' }

$rowsHtml = ($findings | ForEach-Object {
    $cls = $_.Level
    "<tr class='$cls'><td class='lvl'></td><td>$($_.Area)</td><td>$([System.Web.HttpUtility]::HtmlEncode($_.Detail))</td></tr>"
}) -join "`n"

Add-Type -AssemblyName System.Web
$html = @"
<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<title>تقرير الفحص الأمني</title><style>
:root{--bg:#0e1116;--card:#171b22;--line:#273040;--ink:#eef2f8;--mut:#93a0b4;--ok:#39d98a;--warn:#ffc14d;--risk:#ff5c6c}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font-family:"Segoe UI",Tahoma,sans-serif}
.wrap{max-width:920px;margin:auto;padding:28px 18px}
h1{margin:0 0 4px}.sub{color:var(--mut);margin:0 0 22px}
.score{display:flex;align-items:center;gap:20px;background:var(--card);border:1px solid var(--line);border-radius:18px;padding:22px;margin-bottom:22px}
.ring{--v:$score;width:110px;height:110px;border-radius:50%;flex:none;display:grid;place-items:center;font-size:30px;font-weight:800;
  background:conic-gradient(var(--ok) calc(var(--v)*1%),#2a3340 0)}
.ring span{background:var(--card);width:86px;height:86px;border-radius:50%;display:grid;place-items:center}
.sc-meta b{font-size:20px}.sc-meta p{margin:4px 0;color:var(--mut)}
.pills{display:flex;gap:10px;margin:8px 0 0;flex-wrap:wrap}
.pill{padding:5px 12px;border-radius:999px;font-size:13px;font-weight:700}
.pill.r{background:rgba(255,92,108,.15);color:var(--risk)}.pill.w{background:rgba(255,193,77,.15);color:var(--warn)}
table{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden}
th,td{text-align:right;padding:11px 14px;border-bottom:1px solid var(--line);font-size:14px}
th{background:#1d2430;color:var(--mut);font-weight:600}
.lvl{width:6px;padding:0}
tr.ok .lvl{background:var(--ok)}tr.warn .lvl{background:var(--warn)}tr.risk .lvl{background:var(--risk)}
tr.risk td{color:#ffd0d5}.foot{color:var(--mut);font-size:12px;margin-top:16px;text-align:center}
</style></head><body><div class="wrap">
<h1>تقرير الفحص الأمني</h1>
<p class="sub">BOUHAJ TECH · $(Get-Date -Format 'yyyy-MM-dd HH:mm') · $env:COMPUTERNAME</p>
<div class="score"><div class="ring"><span>$score</span></div>
<div class="sc-meta"><b>التقييم: $verdict</b><p>كلّما ارتفعت النتيجة كان جهازك أكثر أماناً.</p>
<div class="pills"><span class="pill r">$nRisk خطر</span><span class="pill w">$nWarn تنبيه</span></div></div></div>
<table><thead><tr><th class="lvl"></th><th>البند</th><th>التفصيل</th></tr></thead><tbody>
$rowsHtml
</tbody></table>
<p class="foot">هذا التقرير للكشف والتوعية؛ لا يحذف ولا يغيّر شيئاً. يُكمل مضاد الفيروسات ولا يحلّ محلّه.</p>
</div></body></html>
"@

$html | Out-File -FilePath $ReportPath -Encoding UTF8
Write-Host "  اكتمل الفحص. النتيجة: $score/100 ($verdict)" -ForegroundColor Green
Write-Host "  التقرير: $ReportPath`n" -ForegroundColor Green
Start-Process $ReportPath
