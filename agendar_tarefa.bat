@echo off
chcp 65001 >nul
setlocal

REM === Configurações ===
set TASK_NAME=BackupMedicaoUnificada
set SCRIPT_PATH=%~dp0backup_medicao.py
set CONFIG_PATH=%~dp0config.json

REM Lê o horário do config.json (campo "horario_execucao")
for /f "tokens=2 delims=:," %%a in ('findstr "horario_execucao" "%CONFIG_PATH%"') do (
    set RAW=%%a
)
REM Remove aspas e espaços
set HORARIO=%RAW:"=%
set HORARIO=%HORARIO: =%

echo.
echo ============================================
echo  Agendamento do Robô de Backup - Medição
echo ============================================
echo.
echo  Tarefa: %TASK_NAME%
echo  Script: %SCRIPT_PATH%
echo  Horário: %HORARIO%
echo  Frequência: Diária
echo.

REM Detecta o Python
where python >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo [ERRO] Python não encontrado no PATH.
    echo Instale o Python e tente novamente.
    pause
    exit /b 1
)

for /f "delims=" %%p in ('where python') do set PYTHON_PATH=%%p

echo  Python: %PYTHON_PATH%
echo.

REM Remove tarefa anterior se existir
schtasks /delete /tn "%TASK_NAME%" /f >nul 2>&1

REM Cria a tarefa agendada
schtasks /create /tn "%TASK_NAME%" /tr "\"%PYTHON_PATH%\" \"%SCRIPT_PATH%\"" /sc daily /st %HORARIO% /rl HIGHEST /f

if %ERRORLEVEL% equ 0 (
    echo.
    echo [OK] Tarefa agendada com sucesso!
    echo     Será executada diariamente às %HORARIO%.
    echo.
    echo Para alterar o horário, edite "horario_execucao" em config.json
    echo e execute este script novamente.
) else (
    echo.
    echo [ERRO] Falha ao agendar a tarefa.
    echo Tente executar este script como Administrador.
)

echo.
pause
