#!/usr/bin/env python3.11
"""
Automatização completa da transferência de blocos de quadros Slice.
Integra extração, validação e remoção de blocos.
"""

import asyncio
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

try:
    from playwright.async_api import async_playwright
except ImportError:
    print("Error: playwright not installed.")
    sys.exit(1)

SKILL_ROOT = Path(__file__).resolve().parent.parent
PROJECT_ROOT = SKILL_ROOT.parents[2]
DATA_OUTPUT_PATH = PROJECT_ROOT / "data_output"


class TransferBoardBlocks:
    def __init__(self, state_path: Path = None):
        """Initialize transfer manager."""
        self.data_output_path = DATA_OUTPUT_PATH
        self.name_prefix = "transfered"
        self.state_path = state_path or (
            PROJECT_ROOT / "configs" / "transfer-from-board.slice-state.json"
        )

    async def new_context(self, browser):
        if not self.state_path.is_file():
            raise FileNotFoundError(
                f"Estado da sessão Slice ausente: {self.state_path}. "
                "Configure a sessão antes de executar a transferência."
            )
        return await browser.new_context(storage_state=str(self.state_path))
    
    def get_next_counter(self) -> int:
        """Get the next counter by finding the highest existing counter."""
        pattern = re.compile(r"tmd_trf(\d+)_[^/]+\.md")
        numbers = (
            int(match.group(1))
            for path in self.data_output_path.rglob("*")
            if path.is_file() and (match := pattern.fullmatch(path.name))
        )
        return max(numbers, default=0) + 1
    
    async def extract_blocks_from_board(self, url: str) -> list[dict]:
        """Extract all blocks from a Slice board."""
        blocks = []
        
        async with async_playwright() as p:
            browser = await p.chromium.launch()
            try:
                context = await self.new_context(browser)
                page = await context.new_page()
                print(f"  Opening: {url}")
                await page.goto(url, wait_until="domcontentloaded", timeout=30000)
                await page.wait_for_timeout(5000)
                await page.locator('[title="Maximize this area"]').first.wait_for(timeout=30000)
                if await page.get_by_text("I AGREE TO TERMS", exact=True).first.is_visible():
                    raise RuntimeError(
                        "O Slice solicita aceite dos termos; renove a sessão antes de transferir."
                    )
                
                # Find textareas with content
                textareas = await page.query_selector_all("textarea")
                
                for idx, textarea in enumerate(textareas):
                    content = await textarea.input_value()
                    
                    if content.strip():
                        if not await textarea.is_enabled():
                            raise RuntimeError(
                                "O quadro não está editável; verifique os termos e a sessão Slice."
                            )
                        blocks.append({
                            "type": "textarea",
                            "index": idx,
                            "content": content,
                            "url": url
                        })
                
                print(f"  Found {len(blocks)} block(s)")
                return blocks
                
            finally:
                await browser.close()
    
    def destination(self, counter: int, content: str) -> tuple[Path, str, bool, bool]:
        """Resolve leading directives and return the destination and file body."""
        directives = {}
        lines = content.splitlines(keepends=True)
        pattern = re.compile(r"(folder|filename): ?([^\r\n]*)(?:\r\n|\n|\r)?")
        matches = []
        position = 0
        while position < len(lines):
            match = pattern.fullmatch(lines[position])
            if match:
                matches.append(match)
                position += 1
            elif (matches and not lines[position].strip()
                  and position + 1 < len(lines)
                  and pattern.fullmatch(lines[position + 1])):
                position += 1
            else:
                break

        if matches and position < len(lines) and lines[position].rstrip("\r\n") == "---":
            body_start = position + 1
        else:
            matches = []
            for line in lines:
                match = pattern.fullmatch(line)
                if not match:
                    break
                matches.append(match)
            body_start = len(matches)

        for match in matches:
            name, value = match.groups()
            if name in directives or not value.strip():
                raise ValueError(f"Diretiva {name} duplicada ou vazia")
            directives[name] = value

        data_output = self.data_output_path.resolve()
        project = data_output.parent
        folder = directives.get("folder")
        destination = data_output
        if folder is not None:
            folder_path = Path(folder)
            parts = folder_path.parts
            if project.name == "PromptStore" and parts[:2] == ("Transfer", "data_output"):
                raise ValueError("Atualize o caminho antigo Transfer/data_output para PromptStore/data_output")
            if folder_path.is_absolute():
                if folder_path == data_output or data_output in folder_path.parents:
                    destination = folder_path
                elif parts[1:3] == (project.name, "data_output"):
                    destination = project.joinpath(*parts[2:])
                elif parts[1:2] == ("data_output",):
                    destination = project.joinpath(*parts[1:])
                else:
                    raise ValueError("folder deve apontar para dentro da data_output do projeto")
            elif parts[:2] == (project.name, "data_output"):
                destination = project.joinpath(*parts[1:])
            elif parts[:1] == ("data_output",):
                destination = project.joinpath(*parts)
            else:
                destination = data_output / folder_path
            destination = destination.resolve()
            if not destination.is_relative_to(data_output):
                raise ValueError("folder deve apontar para dentro da data_output do projeto")

        filename = directives.get("filename")
        if filename is not None:
            if filename in (".", "..") or "/" in filename or "\\" in filename or "\0" in filename:
                raise ValueError("filename deve ser um nome de arquivo, sem caminhos")
        else:
            filename = f"tmd_trf{counter:04d}_{self.name_prefix}.md"
        return (
            destination / filename,
            "".join(lines[body_start:]),
            "filename" in directives,
            bool(directives),
        )

    def formatted_content(self, filepath: Path, content: str) -> str:
        return f"""{'*' * 30}
{filepath.absolute()}
{'*' * 30}
tags: 
{'*' * 30}

{content}

{'*' * 30}
{'*' * 30}
"""

    def create_file(self, counter: int, content: str) -> Path:
        """Create a file without overwriting an existing destination."""
        filepath, body, custom_filename, has_directives = self.destination(counter, content)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        try:
            file = filepath.open("x", encoding="utf-8", newline="")
        except FileExistsError:
            if not custom_filename:
                raise
            filepath = filepath.with_name(filepath.name + ".new")
            file = filepath.open("x", encoding="utf-8", newline="")
        with file:
            file.write(body if has_directives else self.formatted_content(filepath, body))
        return filepath
    
    def validate_file(self, filepath: Path, original_content: str, counter: int) -> bool:
        """Validate that the file contains the correct content."""
        expected_path, body, custom_filename, has_directives = self.destination(
            counter, original_content
        )
        allowed_paths = {expected_path}
        if custom_filename and (expected_path.exists() or expected_path.is_symlink()):
            allowed_paths.add(expected_path.with_name(expected_path.name + ".new"))
        with filepath.open(encoding="utf-8", newline="") as file:
            actual_content = file.read()

        expected_content = body if has_directives else self.formatted_content(filepath, body)
        if filepath in allowed_paths and actual_content == expected_content:
            print(f"    ✓ Content matches")
            return True
        else:
            print(f"    ✗ File content or format mismatch")
            return False
    
    async def remove_validated_blocks_from_board(
        self, url: str, validated_blocks: list[dict]
    ) -> bool:
        """Remove only validated blocks and verify their persisted removal."""
        if not validated_blocks:
            return True

        async with async_playwright() as p:
            browser = await p.chromium.launch()
            try:
                context = await self.new_context(browser)
                page = await context.new_page()
                await page.goto(url, wait_until="domcontentloaded", timeout=30000)
                await page.wait_for_timeout(5000)

                textarea_locator = page.locator("textarea")
                initial_values = [
                    await textarea_locator.nth(index).input_value()
                    for index in range(await textarea_locator.count())
                ]
                initial_counts = Counter(value for value in initial_values if value.strip())
                removal_counts = Counter(block["content"] for block in validated_blocks)

                if initial_counts != removal_counts:
                    print("    ✗ Board content changed since extraction; nothing removed")
                    return False

                for block in validated_blocks:
                    index = block["index"]
                    if not isinstance(index, int) or index < 0 or index >= len(initial_values):
                        print("    ✗ Block index is no longer available; nothing removed")
                        return False
                    textarea = page.locator("textarea").nth(index)
                    if await textarea.input_value() != block["content"]:
                        print("    ✗ Block identity changed; stopping removal")
                        return False
                    if not await textarea.is_enabled() or not await textarea.is_editable():
                        print("    ✗ Board is not editable (check the Slice terms dialog); nothing removed")
                        return False

                # Deleting a card can shift subsequent textarea indexes.
                for block in sorted(validated_blocks, key=lambda item: item["index"], reverse=True):
                    textarea = page.locator("textarea").nth(block["index"])
                    if await textarea.input_value() != block["content"]:
                        print("    ✗ Block identity changed; stopping removal")
                        return False
                    await textarea.click()
                    await textarea.press("Control+A")
                    await textarea.press("Backspace")
                    await textarea.evaluate("element => element.blur()")
                    await page.wait_for_timeout(1000)

                await page.wait_for_timeout(2000)
                await page.reload(wait_until="domcontentloaded", timeout=30000)
                await page.wait_for_timeout(2000)
                remaining_values = await page.locator("textarea").evaluate_all(
                    "elements => elements.map(element => element.value)"
                )
                remaining_counts = Counter(value for value in remaining_values if value.strip())

                if remaining_counts != initial_counts - removal_counts:
                    print("    ✗ Board content after removal does not match the expected content")
                    return False

                print(f"    ✓ {len(validated_blocks)} validated block(s) removed and verified")
                return True
            finally:
                await browser.close()
    
    async def process_boards(self, board_urls: dict[str, str]) -> None:
        """Process all boards: extract, save, validate, and remove."""
        print("=" * 60)
        print("TRANSFERÊNCIA DE BLOCOS DO SLICE")
        print("=" * 60)
        
        counter = self.get_next_counter()
        print(f"\nProxímo contador: {counter:04d}\n")
        
        all_results = []

        for board_name, url in board_urls.items():
            print(f"\n{'=' * 60}")
            print(f"Processando: {board_name}")
            print(f"{'=' * 60}")
            
            print("\n[1/4] Extraindo todos os blocos...")
            blocks = await self.extract_blocks_from_board(url)
            files_created = []

            for block in blocks:
                counter = max(counter, self.get_next_counter())
                filepath = self.create_file(counter, block['content'])
                print(f"    Criado: {filepath.name}")
                files_created.append({
                    "path": filepath,
                    "counter": counter,
                    "content": block['content'],
                    "index": block['index']
                })
                counter += 1

            all_results.append({
                "board": board_name,
                "url": url,
                "files": files_created,
            })

        print("\n[2/4] Validando todos os arquivos antes de qualquer remoção...")
        for result in all_results:
            for file_info in result["files"]:
                if not self.validate_file(
                    file_info["path"], file_info["content"], file_info["counter"]
                ):
                    raise RuntimeError(
                        f"Falha de validação: {file_info['path']}; nenhum bloco foi removido"
                    )

        print("\n[3/4] Abrindo arquivos no VS Code...")
        for result in all_results:
            for file_info in result["files"]:
                subprocess.run(['code', '--reuse-window', str(file_info['path'])], check=True)

        print("\n[4/4] Removendo e verificando blocos...")
        for result in all_results:
            if not await self.remove_validated_blocks_from_board(result["url"], result["files"]):
                raise RuntimeError(
                    f"Remoção incompleta em {result['board']}; arquivos locais preservados"
                )
            print(f"  {result['board']}: {len(result['files'])} bloco(s)")


async def main():
    """Main entry point."""
    config_file = (
        Path(sys.argv[1]).expanduser()
        if len(sys.argv) > 1
        else PROJECT_ROOT / "configs" / "transfer-from-board.config.json"
    )

    if len(sys.argv) > 2:
        print("Error: provide at most one configuration file.")
        sys.exit(2)

    missing_directories = [
        path for path in (PROJECT_ROOT / "configs", DATA_OUTPUT_PATH)
        if not path.is_dir()
    ]
    if missing_directories:
        paths = "\n".join(f"  - {path}" for path in missing_directories)
        print(
            "Error: required project directories are missing or are not directories:\n"
            f"{paths}\n"
            "Run scripts/setup.py from either transfer skill, then complete its manual steps."
        )
        sys.exit(1)

    try:
        with config_file.open(encoding="utf-8") as file:
            config = json.load(file)
    except OSError as error:
        print(f"Error: cannot read config file {config_file}: {error}")
        sys.exit(1)
    except json.JSONDecodeError as error:
        print(f"Error: invalid JSON in {config_file}: {error}")
        sys.exit(1)

    if not isinstance(config, dict):
        print(f"Error: config must contain a JSON object: {config_file}")
        sys.exit(1)

    state_path = PROJECT_ROOT / "configs" / "transfer-from-board.slice-state.json"
    if not state_path.is_file():
        print(
            f"Error: Slice session state is missing: {state_path}. "
            "Ask the user to configure the session manually; do not create or accept terms automatically."
        )
        sys.exit(1)

    configured_boards = config.get("boards")
    if not isinstance(configured_boards, list):
        print("Error: config 'boards' must be a list.")
        sys.exit(1)

    boards = {}
    for index, board in enumerate(configured_boards):
        if not isinstance(board, dict):
            print(f"Error: boards[{index}] must be an object.")
            sys.exit(1)
        enabled = board.get("enabled")
        if not isinstance(enabled, bool):
            print(f"Error: boards[{index}].enabled must be a boolean.")
            sys.exit(1)
        if not enabled:
            continue

        name = board.get("name")
        url = board.get("url")
        if not isinstance(name, str) or not name.strip():
            print(f"Error: boards[{index}].name must be a non-empty string.")
            sys.exit(1)
        if not isinstance(url, str) or not url.strip():
            print(f"Error: boards[{index}].url must be a non-empty string.")
            sys.exit(1)
        if name in boards:
            print(f"Error: duplicate board name in config: {name}")
            sys.exit(1)
        boards[name] = url

    if not boards:
        print("Error: config contains no enabled boards.")
        sys.exit(1)

    output = config.get("output", {})
    if not isinstance(output, dict):
        print("Error: config 'output' must be an object.")
        sys.exit(1)
    configured_data_output_path = output.get("library_path")
    if configured_data_output_path is not None:
        if not isinstance(configured_data_output_path, str) or not configured_data_output_path.strip():
            print("Error: output.library_path must be a non-empty string.")
            sys.exit(1)
        data_output_path = Path(configured_data_output_path).expanduser()
        if not data_output_path.is_absolute():
            data_output_path = PROJECT_ROOT / data_output_path
        if data_output_path.resolve() != DATA_OUTPUT_PATH.resolve():
            print(f"Error: output.library_path must point to {DATA_OUTPUT_PATH}.")
            sys.exit(1)

    manager = TransferBoardBlocks()
    await manager.process_boards(boards)


if __name__ == "__main__":
    asyncio.run(main())
