param(
    [string]$TaskName = "LaptopControllerBot"
)

$projectRoot = Split-Path -Parent $PSScriptRoot
$pythonw = Join-Path $projectRoot "venv\Scripts\pythonw.exe"
$mainPy = Join-Path $projectRoot "main.py"

if (-not (Test-Path $pythonw)) {
    throw "pythonw.exe not found. Expected: $pythonw"
}

if (-not (Test-Path $mainPy)) {
    throw "main.py not found. Expected: $mainPy"
}

$action = New-ScheduledTaskAction -Execute $pythonw -Argument "`"$mainPy`"" -WorkingDirectory $projectRoot
$trigger = New-ScheduledTaskTrigger -AtLogOn
$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable

Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Force
Write-Host "Registered startup task '$TaskName' (logon, hidden)."