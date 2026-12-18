#!/usr/bin/env python3.11
"""Prepare shared local prerequisites for both Slice transfer skills."""

import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[4]


def setup(root: Path) -> int:
    configs = root / "configs"
    output = root / "data_output"
    config_path = configs / "transfer-from-board.config.json"
    state_path = configs / "transfer-from-board.slice-state.json"

    try:
        for directory in (configs, output):
            if directory.is_symlink():
                raise ValueError(f"O diretório não pode ser um link simbólico: {directory}")
            directory.mkdir(exist_ok=True)
            print(f"Diretório disponível: {directory}")

        try:
            with config_path.open("x", encoding="utf-8") as file:
                json.dump({"boards": [], "output": {"library_path": "data_output"}}, file, indent=2)
                file.write("\n")
            print(f"Configuração inicial criada: {config_path}")
        except FileExistsError:
            print(f"Configuração existente preservada: {config_path}")

        try:
            with config_path.open(encoding="utf-8") as file:
                config = json.load(file)
        except (json.JSONDecodeError, UnicodeDecodeError) as error:
            raise ValueError(f"JSON inválido em {config_path}: {error}") from error
        if not isinstance(config, dict) or not isinstance(config.get("boards"), list):
            raise ValueError(f"A configuração deve conter uma lista 'boards': {config_path}")

        pending = []
        enabled = []
        for index, board in enumerate(config["boards"]):
            if not isinstance(board, dict) or not isinstance(board.get("enabled"), bool):
                raise ValueError(f"boards[{index}] deve ser um objeto com 'enabled' booleano")
            if board["enabled"]:
                name, url = board.get("name"), board.get("url")
                if not isinstance(name, str) or not name.strip() or not isinstance(url, str) or not url.strip():
                    raise ValueError(f"boards[{index}] habilitado precisa de nome e URL não vazios")
                if any(name == previous[0] or url == previous[1] for previous in enabled):
                    raise ValueError("Quadros habilitados não podem repetir nome ou URL")
                enabled.append((name, url))
        if not enabled:
            pending.append(f"Informe nome e URL dos quadros em {config_path} e habilite ao menos um.")

        output_config = config.get("output", {})
        if not isinstance(output_config, dict):
            raise ValueError("A configuração 'output' deve ser um objeto")
        library_path = output_config.get("library_path")
        if library_path is not None:
            if not isinstance(library_path, str) or not library_path.strip():
                raise ValueError("output.library_path deve ser um caminho não vazio")
            destination = Path(library_path).expanduser()
            if not destination.is_absolute():
                destination = root / destination
            if destination.resolve() != output.resolve():
                raise ValueError(f"output.library_path deve apontar para {output}")

        if not state_path.exists():
            pending.append(
                f"Configure manualmente a sessão Slice em {state_path}; "
                "faça login e aceite os termos somente se concordar."
            )
        elif not state_path.is_file():
            raise ValueError(f"O estado da sessão não é um arquivo: {state_path}")
        else:
            print(f"Estado de sessão existente preservado: {state_path}")
            try:
                with state_path.open(encoding="utf-8") as file:
                    state = json.load(file)
            except (json.JSONDecodeError, UnicodeDecodeError):
                pending.append(f"Reconfigure manualmente o estado de sessão inválido: {state_path}.")
            else:
                if not isinstance(state, dict) or not isinstance(state.get("cookies"), list) or not isinstance(state.get("origins"), list):
                    pending.append(f"Reconfigure manualmente o estado de sessão inválido: {state_path}.")
                else:
                    print("A validade da sessão deve ser verificada manualmente.")

        print("\nConfigurações manuais pendentes:")
        if pending:
            for item in pending:
                print(f"- {item}")
        else:
            print("- Nenhuma identificada; confirme que a sessão Slice está válida.")
        print(f"Consulte {Path(__file__).resolve().parents[1] / 'docs' / 'README.md'} para sessão e dependências.")
        print("Mantenha configs/ fora do Git e o estado de sessão privado.")
        return 0
    except (OSError, ValueError) as error:
        print(f"Erro no setup: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(setup(PROJECT_ROOT))
