<#
===============================================================================
  مُثبِّت ومُحدِّث البرامج التلقائي  —  App Setup & Auto-Updater
  by Mohamed Bouhaj / BOUHAJ TECH

  ماذا يفعل؟ (روح الأتمتة)
    1) يثبّت قائمة برامجك المفضّلة دفعةً واحدة عبر winget (مدير حزم ويندوز).
    2) يحدّث كل البرامج المثبّتة على جهازك بأمر واحد.
    3) (اختياري) يُنشئ مهمّة مجدولة تحدّث كل شيء أسبوعياً تلقائياً.

    جهاز جديد؟ شغّله مرة فيُجهّز كل أدواتك. كل أسبوع؟ يبقى كل شيء محدَّثاً وحده.

  الاستعمال:
    .\Invoke-AppAutomation.ps1                 # يحدّث كل البرامج المثبّتة
    .\Invoke-AppAutomation.ps1 -Install        # يثبّت قائمة $Apps أدناه
    .\Invoke-AppAutomation.ps1 -Schedule       # يجدول تحديثاً أسبوعياً تلقائياً

  المتطلبات: ويندوز 10/11 (winget مدمج). عدّل قائمة $Apps كما تشاء.
===============================================================================
#>

[CmdletBinding()]
param(
    [switch]$Install,          # ثبّت قائمة البرامج
    [switch]$Schedule,         # اجدول تحديثاً أسبوعياً
    [switch]$Quiet             # بلا إيقاف انتظار
)

# ---- عدّل قائمتك هنا: معرّفات winget (اعرف المعرّف عبر: winget search اسم) ----
$Apps = @(
    'Google.Chrome',
    'Mozilla.Firefox',
    '7zip.7zip',
    'VideoLAN.VLC',
    'Notepad++.Notepad++',
    'Microsoft.VisualStudioCode',
    'Git.Git',
    'Python.Python.3.12',
    'Microsoft.PowerToys'
)

$ErrorActionPreference = 'Stop'
$log = "$env:USERPROFILE\Desktop\AppAutomation_$(Get-Date -Format yyyyMMdd).log"

function Write-Log($msg, $color = 'Gray') {
    $line = "[{0}] {1}" -f (Get-Date -Format 'HH:mm:ss'), $msg
    Write-Host "  $line" -ForegroundColor $color
    Add-Content -Path $log -Value $line
}

# تأكّد من وجود winget
if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
    Write-Host "  winget غير متوفّر. ثبّت 'App Installer' من متجر Microsoft ثم أعِد المحاولة." -ForegroundColor Red
    return
}

Write-Host "`n  مُثبِّت ومُحدِّث البرامج التلقائي" -ForegroundColor Cyan
Write-Log "بدء العملية. السجلّ: $log"

# 1) تثبيت القائمة
if ($Install) {
    Write-Log "تثبيت $($Apps.Count) برنامجاً..." 'Yellow'
    foreach ($id in $Apps) {
        # هل هو مثبّت أصلاً؟
        $exists = (winget list --id $id -e) 2>$null | Select-String $id
        if ($exists) { Write-Log "موجود مسبقاً: $id" 'DarkGray'; continue }
        Write-Log "تثبيت: $id" 'White'
        winget install --id $id -e --silent --accept-package-agreements --accept-source-agreements | Out-Null
        if ($LASTEXITCODE -eq 0) { Write-Log "تمّ: $id" 'Green' }
        else                     { Write-Log "تعذّر: $id (رمز $LASTEXITCODE)" 'Red' }
    }
}

# 2) تحديث كل البرامج المثبّتة
Write-Log "فحص التحديثات المتاحة لكل البرامج..." 'Yellow'
winget upgrade --all --silent --accept-package-agreements --accept-source-agreements --include-unknown
Write-Log "اكتمل التحديث." 'Green'

# 3) جدولة تحديث أسبوعي تلقائي
if ($Schedule) {
    $isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()
        ).IsInRole([Security.Principal.WindowsBuiltinRole]::Administrator)
    if (-not $isAdmin) { Write-Log "الجدولة تتطلّب تشغيلاً كمسؤول." 'Red'; return }

    $taskName = 'BouhajTech-WeeklyAppUpdate'
    $action   = New-ScheduledTaskAction -Execute 'powershell.exe' `
                 -Argument '-NoProfile -WindowStyle Hidden -Command "winget upgrade --all --silent --accept-package-agreements --accept-source-agreements --include-unknown"'
    $trigger  = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Sunday -At 11am
    $settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -RunOnlyIfNetworkAvailable
    Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger `
        -Settings $settings -Description 'تحديث أسبوعي تلقائي لكل البرامج عبر winget' -Force | Out-Null
    Write-Log "تمّت الجدولة: تحديث كل أحد 11 صباحاً. (اسم المهمة: $taskName)" 'Green'
}

Write-Host "`n  انتهى. راجع السجلّ: $log" -ForegroundColor Green
if (-not $Quiet) { Write-Host "  اضغط Enter للخروج..."; [void](Read-Host) }
