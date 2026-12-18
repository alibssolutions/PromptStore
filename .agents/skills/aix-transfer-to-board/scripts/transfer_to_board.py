#!/usr/bin/env python3.11
"""Copy a directory of losslessly representable text files to Slice."""

import argparse
import asyncio
import json
import os
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
FROM_ROOT = SKILL_ROOT.parent / "aix-transfer-from-board"
sys.path.insert(0, str(FROM_ROOT / "scripts"))

import transfer_from_board
from transfer_from_board import PROJECT_ROOT, TransferBoardBlocks, async_playwright
from playwright.async_api import Error as PlaywrightError

CONFIG = PROJECT_ROOT / "configs" / "transfer-from-board.config.json"
STATE = PROJECT_ROOT / "configs" / "transfer-from-board.slice-state.json"


def validate_prerequisites(folder: Path, config_path: Path, state_path: Path) -> None:
    required_directories = [
        PROJECT_ROOT / "configs",
        transfer_from_board.DATA_OUTPUT_PATH,
        folder.expanduser().absolute(),
    ]
    invalid = [
        path for path in required_directories
        if path.is_symlink() or not path.is_dir()
    ]
    if invalid:
        paths = "\n".join(f"  - {path}" for path in invalid)
        raise FileNotFoundError(
            "Diretórios pré-requisito ausentes, inválidos ou links simbólicos:\n"
            f"{paths}\n"
            "Execute scripts/setup.py de uma das skills para preparar o projeto; "
            "confirme ou peça autorização para criar a pasta de origem."
        )
    if not config_path.is_file():
        raise FileNotFoundError(f"Configuração ativa ausente: {config_path}")
    if not state_path.is_file():
        raise FileNotFoundError(
            f"Estado da sessão Slice ausente: {state_path}. "
            "Peça ao usuário que configure a sessão manualmente."
        )


@dataclass(frozen=True)
class SourceFile:
    path: Path
    relative: Path
    content: str
    card: str
    destination: Path


def load_boards(config_path: Path = CONFIG) -> list[tuple[str, str]]:
    with config_path.open(encoding="utf-8") as file:
        config = json.load(file)
    if not isinstance(config, dict) or not isinstance(config.get("boards"), list):
        raise ValueError("A configuração deve conter uma lista 'boards'.")
    boards = []
    for item in config["boards"]:
        if not isinstance(item, dict) or not isinstance(item.get("enabled"), bool):
            raise ValueError("Cada quadro deve ter 'enabled' booleano.")
        if item["enabled"]:
            name, url = item.get("name"), item.get("url")
            if not isinstance(name, str) or not name.strip() or not isinstance(url, str) or not url.strip():
                raise ValueError("Quadros habilitados devem ter nome e URL válidos.")
            if any(name == previous_name or url == previous_url for previous_name, previous_url in boards):
                raise ValueError("Nome ou URL de quadro duplicado.")
            boards.append((name, url))
    if not boards:
        raise ValueError("Nenhum quadro habilitado na configuração.")
    return boards


def collect_files(folder: Path, parser: TransferBoardBlocks) -> list[SourceFile]:
    folder = folder.expanduser().absolute()
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError(f"A origem deve ser uma pasta existente, não um link simbólico: {folder}")
    folder = folder.resolve()
    found = []

    def visit(directory: Path) -> None:
        with os.scandir(directory) as entries:
            ordered = sorted(entries, key=lambda entry: entry.name)
        for entry in ordered:
            path = Path(entry.path)
            if entry.is_symlink():
                continue
            if entry.is_dir(follow_symlinks=False):
                visit(path)
            elif entry.is_file(follow_symlinks=False):
                relative = path.relative_to(folder)
                name = relative.name
                parent = relative.parent.as_posix()
                if any(char in str(relative) for char in "\r\n") or "\\" in name:
                    raise ValueError(f"Nome não representável nas diretivas: {relative}")
                raw = path.read_bytes()
                try:
                    content = raw.decode("utf-8")
                except UnicodeDecodeError as error:
                    raise ValueError(f"Arquivo não é UTF-8: {relative}") from error
                if "\r" in content or "\0" in content:
                    raise ValueError(f"Arquivo não é representável sem alteração no editor: {relative}")
                card = f"folder: {parent}\nfilename: {name}\n---\n{content}"
                destination, body, custom, directives = parser.destination(1, card)
                expected = parser.data_output_path.resolve() / relative
                if not custom or not directives or body != content or destination != expected:
                    raise ValueError(f"Caminho não pode ser reconstruído fielmente pela skill de retorno: {relative}")
                found.append(SourceFile(path, relative, content, card, destination))
            else:
                raise ValueError(f"Entrada não é um arquivo comum: {path}")

    visit(folder)
    return found


def assert_unchanged(source: SourceFile) -> None:
    if source.path.is_symlink() or source.path.read_bytes() != source.content.encode("utf-8"):
        raise RuntimeError(f"Arquivo de origem mudou desde a validação: {source.relative}")


def reconcile(files: list[SourceFile], snapshots: dict[str, list[str]], parser: TransferBoardBlocks) -> set[Path]:
    existing: dict[Path, list[str]] = {}
    for values in snapshots.values():
        for value in values:
            if not value.strip():
                continue
            destination, body, custom, _ = parser.destination(1, value)
            if custom:
                existing.setdefault(destination, []).append(body)
    matched = set()
    for source in files:
        matches = existing.get(source.destination, [])
        if len(matches) > 1 or (matches and matches[0] != source.content):
            raise RuntimeError(f"Conflito ou cópias duplicadas no quadro: {source.relative}")
        if matches:
            matched.add(source.relative)
    return matched


async def snapshot(page) -> list[str]:
    return await page.locator("textarea").evaluate_all(
        """elements => elements
            .filter(e => e.parentElement.parentElement.style.position !== 'fixed')
            .map(e => e.value)"""
    )


async def open_board(page, url: str) -> None:
    await page.goto(url, wait_until="networkidle", timeout=30000)
    await page.wait_for_timeout(5000)
    if await page.get_by_text("I AGREE TO TERMS", exact=True).first.is_visible():
        raise RuntimeError("O Slice solicita aceite dos termos; renove a sessão manualmente.")
    await page.locator('[title="Maximize this area"]').first.wait_for(timeout=10000)


async def find_position(page) -> tuple[float, float] | None:
    return await page.evaluate(
        """() => {
            const areas = [...document.querySelectorAll('[title="Maximize this area"]')]
                .map(e => e.parentElement.parentElement.firstElementChild);
            const cards = [...document.querySelectorAll('textarea')]
                .filter(e => e.parentElement.parentElement.style.position !== 'fixed')
                .map(e => e.parentElement.parentElement.parentElement.getBoundingClientRect());
            for (const area of areas) {
                const r = area.getBoundingClientRect();
                for (let y = r.top + 130; y < r.bottom - 80; y += 180) {
                    for (let x = r.left + 130; x < r.right - 130; x += 200) {
                        const hit = document.elementFromPoint(x, y);
                        if (!(hit === area || area.contains(hit))) continue;
                        if (cards.some(c => x > c.left - 100 && x < c.right + 100 &&
                                            y > c.top - 100 && y < c.bottom + 100)) continue;
                        return [x, y];
                    }
                }
            }
            return null;
        }"""
    )


async def add_card(page, content: str, position: tuple[float, float]) -> None:
    existing_ids = await page.locator("textarea").evaluate_all("es => es.map(e => e.id)")
    await page.bring_to_front()
    await page.mouse.click(*position)
    editor = page.locator("textarea:focus")
    await editor.wait_for(timeout=5000)
    if await editor.count() != 1 or await editor.input_value() or await editor.get_attribute("id") in existing_ids:
        raise RuntimeError("Não foi possível identificar um novo editor vazio com segurança.")
    if not await editor.is_editable():
        raise RuntimeError("O editor do quadro não está habilitado.")
    await editor.fill(content)
    if await editor.input_value() != content:
        raise RuntimeError("O editor alterou o conteúdo; verifique o cartão antes de tentar novamente.")
    await editor.evaluate("element => element.blur()")
    await page.wait_for_timeout(2000)


async def transfer(folder: Path, config_path: Path = CONFIG, state_path: Path = STATE) -> None:
    validate_prerequisites(folder, config_path, state_path)
    parser = TransferBoardBlocks(state_path)
    files = collect_files(folder, parser)
    boards = load_boards(config_path)
    print(f"Pré-validados {len(files)} arquivo(s); links simbólicos ignorados.", flush=True)
    if not files:
        return
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch()
        matched: set[Path] = set()
        verified_files: set[Path] = set()
        uncertain: Path | None = None
        complete = False
        try:
            context = await browser.new_context(storage_state=str(state_path))
            pages = {}
            snapshots = {}
            for name, url in boards:
                page = await context.new_page()
                await open_board(page, url)
                pages[name] = page
                snapshots[name] = await snapshot(page)
            matched = reconcile(files, snapshots, parser)
            for source in files:
                assert_unchanged(source)
            if collect_files(folder, parser) != files:
                raise RuntimeError("A lista de arquivos mudou durante a validação.")
            print(f"Já encontrados e idênticos: {len(matched)}.", flush=True)
            pending = [source for source in files if source.relative not in matched]
            verified = 0
            next_board = 0
            for source in pending:
                assert_unchanged(source)
                selected = None
                for offset in range(len(boards)):
                    index = (next_board + offset) % len(boards)
                    name, _ = boards[index]
                    page = pages[name]
                    await page.reload(wait_until="networkidle", timeout=30000)
                    await page.wait_for_timeout(2000)
                    current = await snapshot(page)
                    if Counter(current) != Counter(snapshots[name]):
                        raise RuntimeError(f"O quadro {name} mudou durante a transferência.")
                    position = await find_position(page)
                    if position is not None:
                        selected = index, name, page, position
                        break
                if selected is None:
                    raise RuntimeError(f"Sem espaço seguro para {source.relative} nos quadros habilitados.")
                index, name, page, position = selected
                print(f"Enviando {source.relative} para {name}...", flush=True)
                uncertain = source.relative
                try:
                    await add_card(page, source.card, position)
                    await page.reload(wait_until="networkidle", timeout=30000)
                    await page.wait_for_timeout(3000)
                    current = await snapshot(page)
                    expected = snapshots[name] + [source.card]
                    if Counter(current) != Counter(expected):
                        raise RuntimeError("Conteúdo persistido difere do esperado.")
                    assert_unchanged(source)
                except Exception as error:
                    raise RuntimeError(
                        f"Envio incerto de {source.relative} em {name}; reconcilie o quadro antes de repetir: {error}"
                    ) from error
                snapshots[name] = current
                next_board = (index + 1) % len(boards)
                verified += 1
                verified_files.add(source.relative)
                uncertain = None
                print(f"  Verificado: {source.relative}", flush=True)
            for name, _ in boards:
                page = pages[name]
                await page.reload(wait_until="networkidle", timeout=30000)
                await page.wait_for_timeout(2000)
                if Counter(await snapshot(page)) != Counter(snapshots[name]):
                    raise RuntimeError(f"O quadro {name} mudou na verificação final.")
            for source in files:
                assert_unchanged(source)
            if collect_files(folder, parser) != files:
                raise RuntimeError("A lista de arquivos mudou durante a transferência.")
            complete = True
            print(f"Concluído: {verified} enviado(s), {len(matched)} já existente(s); originais preservados.", flush=True)
        finally:
            if not complete:
                print("Relatório da execução interrompida:", file=sys.stderr)
                for source in files:
                    if source.relative == uncertain:
                        status = "envio incerto; verificar quadro"
                    elif source.relative in verified_files:
                        status = "enviado e verificado anteriormente"
                    elif source.relative in matched:
                        status = "encontrado anteriormente"
                    else:
                        status = "não enviado"
                    print(f"  {source.relative}: {status}", file=sys.stderr)
            await browser.close()


def main() -> int:
    argument_parser = argparse.ArgumentParser(description=__doc__)
    argument_parser.add_argument("folder", type=Path, help="Pasta de origem")
    args = argument_parser.parse_args()
    try:
        asyncio.run(transfer(args.folder))
    except (OSError, ValueError, RuntimeError, PlaywrightError) as error:
        print(f"Erro: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
