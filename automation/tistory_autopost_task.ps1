# 티스토리 자동 게시를 Windows 작업 스케줄러에 등록한다. (JP-PC 에서 한 번 실행)
#   powershell -ExecutionPolicy Bypass -File automation\tistory_autopost_task.ps1
#   powershell -ExecutionPolicy Bypass -File automation\tistory_autopost_task.ps1 -Time 08:00
#   powershell -ExecutionPolicy Bypass -File automation\tistory_autopost_task.ps1 -Remove
param(
    [string]$Time = "08:00",          # jpcorps.com 은 07:30 KST 에 글이 뜬다. 그 뒤로.
    [switch]$Remove
)

$name = "jpcorps-tistory-autopost"
if ($Remove) {
    Unregister-ScheduledTask -TaskName $name -Confirm:$false
    "삭제: $name"
    return
}

$repo = Split-Path -Parent $PSScriptRoot
$python = (Get-Command python).Source
$script = Join-Path $repo "automation\tistory_autopost.py"

$action = New-ScheduledTaskAction -Execute $python -Argument "`"$script`"" -WorkingDirectory $repo
$trigger = New-ScheduledTaskTrigger -Daily -At $Time
# 노트북이 그 시각에 자고 있었으면 깨어난 뒤 바로 돈다. 로그인 창을 띄워야 할 수 있으니 '로그온한 경우에만' 실행.
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -WakeToRun -ExecutionTimeLimit (New-TimeSpan -Hours 1) `
    -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
$principal = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType Interactive -RunLevel Limited

Register-ScheduledTask -TaskName $name -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Force |
    Select-Object TaskName, State
"매일 $Time 에 실행: $python `"$script`""
"로그: $env:LOCALAPPDATA\jpcorps-tistory\logs"
