@echo off
chcp 65001 >nul
schtasks /delete /tn "BackupMedicaoUnificada" /f >nul 2>&1
schtasks /create /tn "BackupMedicaoUnificada" /tr "python \"%~dp0backup_medicao.py\"" /sc daily /st 18:15 /rl HIGHEST /f
if %ERRORLEVEL% equ 0 (
    echo Tarefa agendada com sucesso para 18:15 diariamente.
) else (
    echo ERRO ao agendar. Tente executar como Administrador.
)
