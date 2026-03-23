# Backup diário de planilha Excel com timestamp no nome.
# Mantém no máximo N versões e remove as mais antigas automaticamente.

import json
import logging
import shutil
import sys
import os
from datetime import datetime
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
CONFIG_PATH = SCRIPT_DIR / "config.json"
LOG_DIR = SCRIPT_DIR / "logs"


def setup_logging():
    LOG_DIR.mkdir(exist_ok=True)
    log_file = LOG_DIR / f"backup_{datetime.now().strftime('%Y-%m-%d')}.log"

    logger = logging.getLogger("backup_medicao")
    logger.setLevel(logging.INFO)

    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s", datefmt="%Y-%m-%d %H:%M:%S")

    fh = logging.FileHandler(log_file, encoding="utf-8")
    fh.setFormatter(fmt)
    logger.addHandler(fh)

    ch = logging.StreamHandler()
    ch.setFormatter(fmt)
    logger.addHandler(ch)

    return logger


def load_config(logger):
    if not CONFIG_PATH.exists():
        logger.error(f"Arquivo de configuração não encontrado: {CONFIG_PATH}")
        sys.exit(1)

    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        config = json.load(f)

    required = ["pasta_origem", "nome_arquivo_origem", "pasta_destino", "prefixo_backup", "max_backups"]
    for key in required:
        if key not in config:
            logger.error(f"Chave obrigatória ausente no config.json: '{key}'")
            sys.exit(1)

    return config


def find_source_file(pasta_origem, nome_base, logger):
    """Procura o arquivo de origem aceitando .xlsx e .xlsm. Retorna o mais recente."""
    origem = Path(pasta_origem)

    if not origem.exists():
        logger.error(f"Pasta de origem não existe: {origem}")
        return None

    if not origem.is_dir():
        logger.error(f"Caminho de origem não é uma pasta: {origem}")
        return None

    extensoes = [".xlsx", ".xlsm", ".xls"]
    candidatos = []

    for ext in extensoes:
        for arquivo in origem.glob(f"{nome_base}{ext}"):
            candidatos.append(arquivo)
        # Também tenta com case-insensitive no nome
        for arquivo in origem.iterdir():
            if arquivo.stem.upper() == nome_base.upper() and arquivo.suffix.lower() in extensoes:
                if arquivo not in candidatos:
                    candidatos.append(arquivo)

    if not candidatos:
        logger.error(f"Nenhum arquivo '{nome_base}' (.xlsx/.xlsm/.xls) encontrado em: {origem}")
        return None

    # Seleciona o mais recente por data de modificação
    candidatos.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    escolhido = candidatos[0]

    if len(candidatos) > 1:
        logger.info(f"Encontrados {len(candidatos)} arquivos candidatos. Selecionado o mais recente: {escolhido.name}")
    else:
        logger.info(f"Arquivo de origem encontrado: {escolhido.name}")

    return escolhido


def copy_file(source, dest_dir, prefixo, logger):
    """Copia o arquivo para a pasta de destino com timestamp no nome."""
    destino = Path(dest_dir)

    if not destino.exists():
        try:
            destino.mkdir(parents=True, exist_ok=True)
            logger.info(f"Pasta de destino criada: {destino}")
        except PermissionError:
            logger.error(f"Sem permissão para criar a pasta de destino: {destino}")
            return None
        except OSError as e:
            logger.error(f"Erro ao criar pasta de destino: {e}")
            return None

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    extensao = source.suffix  # Mantém a extensão original (.xlsx ou .xlsm)
    nome_backup = f"{prefixo}_{timestamp}{extensao}"
    dest_path = destino / nome_backup

    try:
        shutil.copy2(str(source), str(dest_path))
        logger.info(f"Backup criado com sucesso: {nome_backup}")
        return dest_path
    except PermissionError:
        logger.error(f"Sem permissão para copiar arquivo para: {dest_path}")
        return None
    except OSError as e:
        if "being used by another process" in str(e).lower() or "used by another" in str(e).lower():
            logger.error(f"Arquivo de origem está em uso/bloqueado: {source.name}. Erro: {e}")
        else:
            logger.error(f"Erro ao copiar arquivo: {e}")
        return None


def apply_retention(dest_dir, prefixo, max_backups, logger):
    """Mantém no máximo max_backups arquivos de backup. Remove os mais antigos."""
    destino = Path(dest_dir)
    pattern = f"{prefixo}_*"

    backups = sorted(destino.glob(pattern), key=lambda p: p.name)

    if len(backups) <= max_backups:
        logger.info(f"Retenção: {len(backups)} backup(s) existente(s), máximo é {max_backups}. Nenhuma exclusão necessária.")
        return

    to_delete = backups[: len(backups) - max_backups]
    logger.info(f"Retenção: {len(backups)} backups encontrados, excluindo {len(to_delete)} mais antigo(s).")

    for arquivo in to_delete:
        try:
            arquivo.unlink()
            logger.info(f"  Excluído: {arquivo.name}")
        except PermissionError:
            logger.warning(f"  Sem permissão para excluir: {arquivo.name}")
        except OSError as e:
            logger.warning(f"  Erro ao excluir {arquivo.name}: {e}")


def main():
    logger = setup_logging()
    inicio = datetime.now()
    logger.info("backup iniciado")

    status = "ok"

    try:
        config = load_config(logger)

        source = find_source_file(config["pasta_origem"], config["nome_arquivo_origem"], logger)
        if source is None:
            status = "erro"
            return

        backup_path = copy_file(source, config["pasta_destino"], config["prefixo_backup"], logger)
        if backup_path is None:
            status = "erro"
            return

        apply_retention(config["pasta_destino"], config["prefixo_backup"], config["max_backups"], logger)

    except Exception as e:
        logger.error(f"erro inesperado: {e}", exc_info=True)
        status = "erro"
    finally:
        duracao = datetime.now() - inicio
        logger.info(f"finalizado — {status} — {duracao}")

        if status == "erro":
            sys.exit(1)


if __name__ == "__main__":
    main()
