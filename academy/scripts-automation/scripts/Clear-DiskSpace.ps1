<#
===============================================================================
  محرِّر المساحة الذكي  —  Smart Disk Space Reclaimer
  by Mohamed Bouhaj / BOUHAJ TECH

  ماذا يفعل؟
    يحرّر مساحة القرص بأمان: الملفات المؤقتة، ذاكرة تحديثات ويندوز، سلّة
    المهملات، ذاكرة المتصفحات المؤقتة، المصغّرات، سجلّات الأخطاء، وملفات
    Prefetch. يعرض المساحة قبل/بعد، ويكشف أكبر الملفات الملتهمة للقرص.

  الأمان أولاً:
    يعمل افتراضياً في وضع المعاينة (لا يحذف شيئاً، يُريك فقط ما سيُحرَّر).
    للحذف الفعلي أضِف  -Apply :
      .\Clear-DiskSpace.ps1            # معاينة فقط
      .\Clear-DiskSpace.ps1 -Apply     # تنظيف فعلي (يُفضّل كمسؤول)
===============================================================================
#>

[CmdletBinding()]
param(
    [switch]$Apply,                       # بدونه: معاينة فقط
    [int]$TopFiles = 15                   # كم ملفاً كبيراً يُعرض
)

$ErrorActionPreference = 'SilentlyContinue'
$mode = if ($Apply) { 'تنظيف فعلي' } else { 'معاينة فقط (أضِف -Apply للحذف)' }
Write-Host "`n  محرِّر المساحة — الوضع: $mode" -ForegroundColor Cyan

function Get-FreeGB($drive = 'C') {
    [math]::Round((Get-PSDrive $drive).Free / 1GB, 2)
}
$before = Get-FreeGB

# أهداف التنظيف: اسم + مسار + نمط
$targets = @(
    @{ Name='ملفات المستخدم المؤقتة';      Path=$env:TEMP },
    @{ Name='ملفات ويندوز المؤقتة';         Path="$env:WINDIR\Temp" },
    @{ Name='ذاكرة تحديثات ويندوز';          Path="$env:WINDIR\SoftwareDistribution\Download" },
    @{ Name='Prefetch';                     Path="$env:WINDIR\Prefetch" },
    @{ Name='تقارير الأخطاء';                Path="$env:ProgramData\Microsoft\Windows\WER" },
    @{ Name='مصغّرات الصور';                 Path="$env:LOCALAPPDATA\Microsoft\Windows\Explorer"; Filter='thumbcache_*.db' },
    @{ Name='ذاكرة Chrome المؤقتة';          Path="$env:LOCALAPPDATA\Google\Chrome\User Data\Default\Cache" },
    @{ Name='ذاكرة Edge المؤقتة';            Path="$env:LOCALAPPDATA\Microsoft\Edge\User Data\Default\Cache" }
)

function Get-SizeMB($path, $filter) {
    if (-not (Test-Path $path)) { return 0 }
    $items = if ($filter) { Get-ChildItem $path -Filter $filter -Recurse -Force }
             else         { Get-ChildItem $path -Recurse -Force }
    [math]::Round((($items | Measure-Object Length -Sum).Sum) / 1MB, 1)
}

$report = @()
$totalMB = 0
foreach ($t in $targets) {
    $mb = Get-SizeMB $t.Path $t.Filter
    $totalMB += $mb
    $status = 'محسوب'
    if ($Apply -and $mb -gt 0) {
        try {
            if ($t.Filter) { Get-ChildItem $t.Path -Filter $t.Filter -Recurse -Force | Remove-Item -Force -Recurse }
            else           { Get-ChildItem $t.Path -Recurse -Force | Remove-Item -Force -Recurse }
            $status = 'نُظِّف'
        } catch { $status = 'جزئي (ملفات قيد الاستخدام)' }
    }
    $report += [pscustomobject]@{ 'الهدف'=$t.Name; 'ميغابايت'=$mb; 'الحالة'=$status }
    Write-Host ("  {0,-32} {1,8} MB  {2}" -f $t.Name, $mb, $status)
}

# سلّة المهملات
$recycleMB = 0
try {
    $shell = New-Object -ComObject Shell.Application
    $bin = $shell.Namespace(0xA)
    $recycleMB = [math]::Round((($bin.Items() | ForEach-Object { $_.Size } | Measure-Object -Sum).Sum) / 1MB, 1)
    $totalMB += $recycleMB
    if ($Apply -and $recycleMB -gt 0) { Clear-RecycleBin -Force -ErrorAction SilentlyContinue }
    Write-Host ("  {0,-32} {1,8} MB  {2}" -f 'سلّة المهملات', $recycleMB, $(if($Apply){'أُفرِغت'}else{'محسوب'}))
} catch {}

Write-Host ("`n  الإجمالي القابل للتحرير: {0} MB (~{1} GB)" -f [math]::Round($totalMB,1), [math]::Round($totalMB/1024,2)) -ForegroundColor Yellow

# أكبر الملفات في مجلد المستخدم (لتحذفها يدوياً إن شئت)
Write-Host "`n  أكبر $TopFiles ملفاً في مجلدك الشخصي:" -ForegroundColor Cyan
Get-ChildItem $env:USERPROFILE -Recurse -File -Force |
    Sort-Object Length -Descending | Select-Object -First $TopFiles |
    ForEach-Object { Write-Host ("  {0,8:N0} MB   {1}" -f ($_.Length/1MB), $_.FullName) }

if ($Apply) {
    $after = Get-FreeGB
    Write-Host ("`n  المساحة الحرّة: قبل {0} GB ← بعد {1} GB  (+{2} GB)" -f `
        $before, $after, [math]::Round($after-$before,2)) -ForegroundColor Green
} else {
    Write-Host "`n  هذه معاينة. لتنفيذ التنظيف فعلياً شغّل:  .\Clear-DiskSpace.ps1 -Apply" -ForegroundColor Green
}
Write-Host ""
