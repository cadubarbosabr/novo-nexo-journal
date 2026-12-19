<#
.SYNOPSIS
    Registra (ou atualiza) uma tarefa diária no Agendador de Tarefas do Windows
    para gerar automaticamente a edição do jornal NOVO NEXO (últimas 24h).

.EXAMPLE
    .\agendar_edicao_diaria.ps1
    .\agendar_edicao_diaria.ps1 -Hora "06:30"
#>
param(
    [string]$Hora = "07:00",
    [string]$Periodo = "24h"
)

$ErrorActionPreference = "Stop"
$ProjectDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$PythonExe = Join-Path $ProjectDir ".venv\Scripts\python.exe"
$MainPy = Join-Path $ProjectDir "main.py"
$TaskName = "NovoNexo_EdicaoDiaria"

if (-not (Test-Path $PythonExe)) {
    throw "Ambiente virtual não encontrado em: $PythonExe"
}

$Action = New-ScheduledTaskAction `
    -Execute $PythonExe `
    -Argument "`"$MainPy`" generate --period $Periodo" `
    -WorkingDirectory $ProjectDir

$Trigger = New-ScheduledTaskTrigger -Daily -At $Hora
$Settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -StartWhenAvailable

Register-ScheduledTask `
    -TaskName $TaskName `
    -Action $Action `
    -Trigger $Trigger `
    -Settings $Settings `
    -Description "Gera automaticamente a edição diária local do jornal NOVO NEXO." `
    -Force | Out-Null

Write-Host "Tarefa agendada '$TaskName' criada com sucesso para rodar diariamente às $Hora." -ForegroundColor Green
Write-Host "Para remover no futuro: Unregister-ScheduledTask -TaskName '$TaskName' -Confirm:`$false"
