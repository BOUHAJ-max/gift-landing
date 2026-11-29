<#
===============================================================================
  منظِّم سطح المكتب والملفات  —  Desktop & Files Organizer
  by Mohamed Bouhaj / BOUHAJ TECH

  ماذا يفعل؟
    يرتّب الفوضى تلقائياً: يوزّع ملفات سطح المكتب (و«التنزيلات» اختيارياً)
    داخل مجلدات منظّمة حسب النوع: صور، مستندات، فيديو، صوت، مضغوطات، برامج،
    أكواد، وأخرى — مع حلّ تعارض الأسماء، وسجلّ تراجُع يعيد كل شيء كما كان.

  الأمان أولاً:
    يعمل افتراضياً في وضع المعاينة (يُريك الخطة دون تحريك أي ملف).
      .\Organize-Desktop.ps1                      # معاينة
      .\Organize-Desktop.ps1 -Apply               # تنفيذ الترتيب
      .\Organize-Desktop.ps1 -Apply -IncludeDownloads   # يشمل التنزيلات
      .\Organize-Desktop.ps1 -Apply -ByDate       # مجلدات فرعية بالسنة
      .\Organize-Desktop.ps1 -Undo                # تراجع عن آخر ترتيب
===============================================================================
#>

[CmdletBinding()]
param(
    [switch]$Apply,                 # بدونه: معاينة فقط
    [switch]$IncludeDownloads,      # رتّب مجلد التنزيلات أيضاً
    [switch]$ByDate,                # أضِف مجلداً فرعياً بسنة التعديل
    [switch]$Undo                   # أعِد الملفات إلى أماكنها من آخر سجلّ
)

$ErrorActionPreference = 'SilentlyContinue'

# تصنيف الامتدادات إلى مجلدات
$Categories = @{
    'الصور'       = '.jpg','.jpeg','.png','.gif','.bmp','.webp','.svg','.heic','.tiff'
    'المستندات'   = '.pdf','.doc','.docx','.txt','.xls','.xlsx','.ppt','.pptx','.odt','.rtf','.csv','.md'
    'الفيديو'     = '.mp4','.mkv','.mov','.avi','.wmv','.flv','.webm','.m4v'
    'الصوت'       = '.mp3','.wav','.flac','.aac','.ogg','.m4a','.wma'
    'المضغوطات'   = '.zip','.rar','.7z','.tar','.gz','.iso'
    'البرامج'     = '.exe','.msi','.bat','.cmd','.apk','.msix'
    'الأكواد'     = '.ps1','.py','.js','.html','.css','.json','.java','.c','.cpp','.sh','.php','.rb','.go'
}

function Get-Category($ext) {
    foreach ($cat in $Categories.Keys) { if ($Categories[$cat] -contains $ext.ToLower()) { return $cat } }
    return 'أخرى'
}

$Desktop = [Environment]::GetFolderPath('Desktop')
$logFile = Join-Path $Desktop '.organize-log.csv'

# ---------- وضع التراجع ----------
if ($Undo) {
    if (-not (Test-Path $logFile)) { Write-Host "  لا يوجد سجلّ تراجُع." -ForegroundColor Yellow; return }
    $moves = Import-Csv $logFile
    $n = 0
    foreach ($m in ($moves | Sort-Object -Property To -Descending)) {
        if (Test-Path $m.To) { Move-Item -LiteralPath $m.To -Destination $m.From -Force; $n++ }
    }
    Remove-Item $logFile -Force
    Write-Host "  تمّ التراجع عن $n ملفاً. عادت إلى أماكنها الأصلية." -ForegroundColor Green
    return
}

# المجلدات المستهدفة
$roots = @($Desktop)
if ($IncludeDownloads) { $roots += (Join-Path $env:USERPROFILE 'Downloads') }

$mode = if ($Apply) { 'تنفيذ' } else { 'معاينة فقط (أضِف -Apply للترتيب)' }
Write-Host "`n  منظِّم سطح المكتب — الوضع: $mode" -ForegroundColor Cyan

$plan = @()          # الخطة
$moved = @()         # سجلّ النقل الفعلي (للتراجع)
$catNames = $Categories.Keys + 'أخرى'

foreach ($root in $roots) {
    if (-not (Test-Path $root)) { continue }
    Get-ChildItem -LiteralPath $root -File -Force |
        Where-Object { $_.Extension -and $_.Name -ne '.organize-log.csv' } |
        ForEach-Object {
            $cat = Get-Category $_.Extension
            $destDir = Join-Path $root $cat
            if ($ByDate) { $destDir = Join-Path $destDir $_.LastWriteTime.ToString('yyyy') }

            # حلّ تعارض الأسماء
            $target = Join-Path $destDir $_.Name
            $i = 1
            while (Test-Path $target) {
                $target = Join-Path $destDir ("{0}_{1}{2}" -f $_.BaseName, $i, $_.Extension); $i++
            }
            $plan += [pscustomobject]@{ 'الملف'=$_.Name; 'إلى'="$cat"; 'المسار'=$target }

            if ($Apply) {
                if (-not (Test-Path $destDir)) { New-Item -ItemType Directory -Path $destDir -Force | Out-Null }
                Move-Item -LiteralPath $_.FullName -Destination $target -Force
                $moved += [pscustomobject]@{ From=$_.FullName; To=$target }
            }
        }
}

if ($plan.Count -eq 0) { Write-Host "  لا توجد ملفات متفرّقة تحتاج ترتيباً. سطح مكتبك نظيف 👌`n" -ForegroundColor Green; return }

# ملخّص حسب الفئة
Write-Host ""
$plan | Group-Object 'إلى' | Sort-Object Count -Descending | ForEach-Object {
    Write-Host ("  {0,-12} {1,4} ملفاً" -f $_.Name, $_.Count) -ForegroundColor White
}
Write-Host ("`n  الإجمالي: {0} ملفاً" -f $plan.Count) -ForegroundColor Yellow

if ($Apply) {
    $moved | Export-Csv -LiteralPath $logFile -NoTypeInformation -Encoding UTF8
    (Get-Item $logFile).Attributes = 'Hidden'
    Write-Host "  تمّ الترتيب. للتراجع في أي وقت:  .\Organize-Desktop.ps1 -Undo" -ForegroundColor Green
} else {
    Write-Host "  هذه معاينة. للتنفيذ:  .\Organize-Desktop.ps1 -Apply" -ForegroundColor Green
}
Write-Host ""
