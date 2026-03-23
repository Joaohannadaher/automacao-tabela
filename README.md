# Automação Tabela

Faz backup diário de uma planilha Excel com timestamp no nome. Mantém só as N versões mais recentes e deleta as antigas automaticamente.

## Configuração

Edite o `config.json`:

```json
{
    "horario_execucao": "18:15",
    "pasta_origem": "C:\\caminho\\da\\pasta\\origem",
    "nome_arquivo_origem": "nome_do_arquivo",
    "pasta_destino": "C:\\caminho\\da\\pasta\\backup",
    "prefixo_backup": "Backup",
    "max_backups": 7
}
```

`max_backups` define quantas versões ficam guardadas — as mais antigas são removidas quando esse limite é ultrapassado.

## Instalação

```bash
pip install schedule
```

## Rodando

```bash
python backup_medicao.py
```

Fica em loop esperando o horário configurado. Para encerrar: `Ctrl+C`.

## Agendamento

Execute o `agendar_tarefa.bat` como administrador — cria a tarefa no Task Scheduler usando o horário do `config.json`.

Para remover:
```bash
schtasks /delete /tn "BackupMedicaoUnificada" /f
```

## Observações

- Logs em `logs/`
- O backup gerado fica no formato: `Prefixo_2026-03-05_18-15-03.xlsx`
