import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import transfer_from_board as transfer


class TransferTests(unittest.IsolatedAsyncioTestCase):
    async def test_delimited_directives_preserve_only_content_after_separator(self):
        with tempfile.TemporaryDirectory() as directory:
            data_output = Path(directory) / "Transfer" / "data_output"
            with patch.object(transfer, "DATA_OUTPUT_PATH", data_output):
                manager = transfer.TransferBoardBlocks()
                cases = (
                    ("folder: f1\n\nfilename: f11\n---\n\nText\n",
                     data_output / "f1" / "f11", b"\nText\n"),
                    ("filename: f12\r\n \r\nfolder: f1\r\n---\r\nBody\r\n---\r\n",
                     data_output / "f1" / "f12", b"Body\r\n---\r\n"),
                    ("filename: empty\n---\n", data_output / "empty", b""),
                    ("folder: f2\n---\nText", data_output / "f2" / "tmd_trf0004_transfered.md",
                     b"Text"),
                )
                for counter, (source, expected_path, expected_body) in enumerate(cases, 1):
                    with self.subTest(source=source):
                        created = manager.create_file(counter, source)
                        self.assertEqual(created, expected_path)
                        self.assertEqual(created.read_bytes(), expected_body)
                        self.assertTrue(manager.validate_file(created, source, counter))

    async def test_missing_delimiter_keeps_legacy_parsing(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(transfer, "DATA_OUTPUT_PATH", Path(directory)):
            manager = transfer.TransferBoardBlocks()
            source = "folder: f1\n\nfilename: f11\nBody"
            created = manager.create_file(1, source)
            self.assertEqual(created, Path(directory) / "f1" / "tmd_trf0001_transfered.md")
            self.assertEqual(created.read_text(), "\nfilename: f11\nBody")
            self.assertTrue(manager.validate_file(created, source, 1))
            plain = "---\nfilename: ordinary text"
            created = manager.create_file(2, plain)
            self.assertEqual(created.read_text(), manager.formatted_content(created, plain))

    async def test_invalid_delimited_directives_prevent_removal(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(transfer, "DATA_OUTPUT_PATH", Path(directory)):
            manager = transfer.TransferBoardBlocks()
            manager.remove_validated_blocks_from_board = AsyncMock()
            for source in (
                "filename: first\n\nfilename: second\n---\nbody",
                "folder: f1\n\nfilename: \n---\nbody",
            ):
                with self.subTest(source=source):
                    manager.extract_blocks_from_board = AsyncMock(return_value=[
                        {"index": 0, "content": source}
                    ])
                    with self.assertRaises(ValueError):
                        await manager.process_boards({"board": "url"})
            manager.remove_validated_blocks_from_board.assert_not_awaited()

    async def test_directives_create_files_and_validate_before_removal(self):
        with tempfile.TemporaryDirectory() as directory:
            data_output = Path(directory) / "Transfer" / "data_output"
            original = "folder: /Transfer/data_output/f1\nfilename: meu arquivo\n\nTexto\n  final"
            folder_only = "folder: /data_output/f1\nOutro bloco"
            blocks = [
                {"index": 0, "content": original},
                {"index": 1, "content": folder_only},
                {"index": 2, "content": "filename: notas.md\nCorpo"},
                {"index": 3, "content": "Sem diretivas"},
            ]
            with patch.object(transfer, "DATA_OUTPUT_PATH", data_output):
                manager = transfer.TransferBoardBlocks()
                manager.extract_blocks_from_board = AsyncMock(return_value=blocks)

                async def remove(url, copied):
                    self.assertEqual([item["content"] for item in copied], [
                        block["content"] for block in blocks
                    ])
                    for item in copied:
                        self.assertTrue(manager.validate_file(
                            item["path"], item["content"], item["counter"]
                        ))
                    return True

                manager.remove_validated_blocks_from_board = AsyncMock(side_effect=remove)
                with patch.object(transfer.subprocess, "run"):
                    await manager.process_boards({"board": "url"})

                custom = data_output / "f1" / "meu arquivo"
                self.assertEqual(custom.read_text(), "\nTexto\n  final")
                self.assertEqual(
                    (data_output / "f1" / "tmd_trf0002_transfered.md").read_text(),
                    "Outro bloco",
                )
                self.assertEqual((data_output / "notas.md").read_text(), "Corpo")
                default = data_output / "tmd_trf0004_transfered.md"
                self.assertEqual(default.read_text(), (
                    f"{'*' * 30}\n{default}\n{'*' * 30}\ntags: \n{'*' * 30}\n\n"
                    f"Sem diretivas\n\n{'*' * 30}\n{'*' * 30}\n"
                ))
                manager.remove_validated_blocks_from_board.assert_awaited_once()

    async def test_existing_named_file_uses_new_once_without_overwriting(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(transfer, "DATA_OUTPUT_PATH", Path(directory)):
            manager = transfer.TransferBoardBlocks()
            existing = Path(directory) / "notes.md"
            existing.write_text("original")
            source = "filename: notes.md\nnovo"
            created = manager.create_file(1, source)
            self.assertEqual(created, Path(directory) / "notes.md.new")
            self.assertEqual(existing.read_text(), "original")
            self.assertEqual(created.read_text(), "novo")
            self.assertTrue(manager.validate_file(created, source, 1))
            first_copy = created.read_text()
            with self.assertRaises(FileExistsError):
                manager.create_file(2, source)
            self.assertEqual(created.read_text(), first_copy)

    async def test_collision_prevents_all_removal_and_preserves_existing_files(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(transfer, "DATA_OUTPUT_PATH", Path(directory)):
            manager = transfer.TransferBoardBlocks()
            existing = Path(directory) / "notes"
            new = Path(directory) / "notes.new"
            existing.write_text("original")
            new.write_text("previous copy")
            manager.extract_blocks_from_board = AsyncMock(side_effect=[
                [{"index": 0, "content": "first"}],
                [{"index": 0, "content": "filename: notes\nsecond"}],
            ])
            manager.remove_validated_blocks_from_board = AsyncMock()
            with self.assertRaises(FileExistsError):
                await manager.process_boards({"first": "url1", "second": "url2"})
            manager.remove_validated_blocks_from_board.assert_not_awaited()
            self.assertEqual(existing.read_text(), "original")
            self.assertEqual(new.read_text(), "previous copy")

    async def test_validation_checks_destination_and_preserves_later_directives(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(transfer, "DATA_OUTPUT_PATH", Path(directory)):
            manager = transfer.TransferBoardBlocks()
            source = "filename: exact\nbody\nfolder: this is content"
            created = manager.create_file(1, source)
            self.assertTrue(manager.validate_file(created, source, 1))
            self.assertIn("body\nfolder: this is content", created.read_text())
            wrong = Path(directory) / "wrong"
            wrong.write_text("body\nfolder: this is content")
            self.assertFalse(manager.validate_file(wrong, source, 1))
            created.write_text(manager.formatted_content(created, "body\nfolder: this is content"))
            self.assertFalse(manager.validate_file(created, source, 1))
            created.write_text("body")
            self.assertFalse(manager.validate_file(created, source, 1))

    async def test_directive_without_body_creates_empty_file(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(transfer, "DATA_OUTPUT_PATH", Path(directory)):
            manager = transfer.TransferBoardBlocks()
            source = "filename: empty\n"
            created = manager.create_file(1, source)
            self.assertEqual(created.read_bytes(), b"")
            self.assertTrue(manager.validate_file(created, source, 1))

    async def test_invalid_directives_stop_before_removal(self):
        with tempfile.TemporaryDirectory() as directory:
            data_output = Path(directory) / "Transfer" / "data_output"
            with patch.object(transfer, "DATA_OUTPUT_PATH", data_output):
                manager = transfer.TransferBoardBlocks()
                outside = Path(directory) / "outside"
                data_output.mkdir(parents=True)
                outside.mkdir()
                (data_output / "link").symlink_to(outside, target_is_directory=True)
                for source in (
                    "folder: ../outside\ncontent",
                    "folder: /etc\ncontent",
                    "folder: link/subdir\ncontent",
                    "filename: ../outside\ncontent",
                    "filename: \ncontent",
                    "folder: f1\nfolder: f2\ncontent",
                ):
                    with self.subTest(source=source), self.assertRaises(ValueError):
                        manager.create_file(1, source)
                manager.extract_blocks_from_board = AsyncMock(return_value=[
                    {"index": 0, "content": "folder: ../outside\ncontent"}
                ])
                manager.remove_validated_blocks_from_board = AsyncMock()
                with self.assertRaises(ValueError):
                    await manager.process_boards({"board": "url"})
                manager.remove_validated_blocks_from_board.assert_not_awaited()
                self.assertEqual(list(outside.iterdir()), [])

    async def test_counter_includes_subdirectories_and_body_line_endings_are_preserved(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(transfer, "DATA_OUTPUT_PATH", Path(directory)):
            manager = transfer.TransferBoardBlocks()
            nested = Path(directory) / "nested"
            nested.mkdir()
            (nested / "tmd_trf0099_other.md").write_text("existing")
            self.assertEqual(manager.get_next_counter(), 100)
            source = "filename: exato\r\n\r\nconteúdo\r\n"
            created = manager.create_file(100, source)
            self.assertTrue(manager.validate_file(created, source, 100))
            self.assertEqual(created.read_bytes(), b"\r\nconte\xc3\xbado\r\n")

    async def test_data_output_defaults_to_project_root(self):
        manager = transfer.TransferBoardBlocks()
        self.assertEqual(
            manager.data_output_path, Path(__file__).resolve().parents[4] / "data_output"
        )

    async def test_folder_directives_resolve_inside_renamed_output(self):
        with tempfile.TemporaryDirectory() as directory:
            data_output = Path(directory) / "Transfer" / "data_output"
            with patch.object(transfer, "DATA_OUTPUT_PATH", data_output):
                manager = transfer.TransferBoardBlocks()
                for folder in (
                    "f1", "data_output/f1", "Transfer/data_output/f1",
                    "/data_output/f1", "/Transfer/data_output/f1",
                    str(data_output / "f1"),
                ):
                    with self.subTest(folder=folder):
                        path, body, _, _ = manager.destination(1, f"folder: {folder}\ntext")
                        self.assertEqual(path, data_output / "f1" / "tmd_trf0001_transfered.md")
                        self.assertEqual(body, "text")
                with self.assertRaises(ValueError):
                    manager.destination(1, "folder: /Transfer/library/f1\ntext")

    async def test_promptstore_paths_and_legacy_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            data_output = Path(directory) / "PromptStore" / "data_output"
            with patch.object(transfer, "DATA_OUTPUT_PATH", data_output):
                manager = transfer.TransferBoardBlocks()
                for folder in (
                    "f1", "data_output/f1", "PromptStore/data_output/f1",
                    "/data_output/f1", "/PromptStore/data_output/f1",
                    str(data_output / "f1"),
                ):
                    with self.subTest(folder=folder):
                        path, _, _, _ = manager.destination(1, f"folder: {folder}\ntext")
                        self.assertEqual(path, data_output / "f1" / "tmd_trf0001_transfered.md")
                for folder in (
                    "Transfer/data_output/f1",
                    "/Transfer/data_output/f1",
                    str(Path(directory) / "Transfer" / "data_output" / "f1"),
                ):
                    with self.subTest(folder=folder), self.assertRaises(ValueError):
                        manager.destination(1, f"folder: {folder}\ntext")

    async def test_default_config_uses_project_data_output(self):
        with tempfile.TemporaryDirectory() as directory:
            project_root = Path(directory)
            (project_root / "configs").mkdir()
            (project_root / "data_output").mkdir()
            (project_root / "configs" / "transfer-from-board.slice-state.json").write_text("{}")
            (project_root / "configs" / "transfer-from-board.config.json").write_text(json.dumps({
                "boards": [{"name": "board", "url": "https://example.test", "enabled": True}],
                "output": {"library_path": "data_output"},
            }))
            with patch.object(transfer, "PROJECT_ROOT", project_root):
                with patch.object(transfer, "DATA_OUTPUT_PATH", project_root / "data_output"):
                    with patch.object(sys, "argv", ["transfer_from_board.py"]):
                        with patch.object(
                            transfer.TransferBoardBlocks, "process_boards", new_callable=AsyncMock
                        ) as process:
                            await transfer.main()
            process.assert_awaited_once()

    async def test_main_rejects_missing_required_directory_without_creating_it(self):
        with tempfile.TemporaryDirectory() as directory:
            project_root = Path(directory)
            (project_root / "configs").mkdir()
            (project_root / "configs" / "transfer-from-board.config.json").write_text("{}")
            data_output = project_root / "data_output"
            with patch.object(transfer, "PROJECT_ROOT", project_root):
                with patch.object(transfer, "DATA_OUTPUT_PATH", data_output):
                    with patch.object(sys, "argv", ["transfer_from_board.py"]):
                        with self.assertRaises(SystemExit) as error:
                            await transfer.main()
            self.assertEqual(error.exception.code, 1)
            self.assertFalse(data_output.exists())

    async def test_main_rejects_missing_session_state_before_processing(self):
        with tempfile.TemporaryDirectory() as directory:
            project_root = Path(directory)
            (project_root / "configs").mkdir()
            (project_root / "data_output").mkdir()
            (project_root / "configs" / "transfer-from-board.config.json").write_text(json.dumps({
                "boards": [{"name": "board", "url": "https://example.test", "enabled": True}],
            }))
            with patch.object(transfer, "PROJECT_ROOT", project_root):
                with patch.object(transfer, "DATA_OUTPUT_PATH", project_root / "data_output"):
                    with patch.object(sys, "argv", ["transfer_from_board.py"]):
                        with patch.object(
                            transfer.TransferBoardBlocks, "process_boards", new_callable=AsyncMock
                        ) as process:
                            with self.assertRaises(SystemExit) as error:
                                await transfer.main()
            self.assertEqual(error.exception.code, 1)
            process.assert_not_awaited()

    async def test_default_session_state_uses_project_configs(self):
        with tempfile.TemporaryDirectory() as directory:
            project_root = Path(directory)
            with patch.object(transfer, "PROJECT_ROOT", project_root):
                with patch.object(transfer, "DATA_OUTPUT_PATH", project_root / "data_output"):
                    manager = transfer.TransferBoardBlocks()
            self.assertEqual(
                manager.state_path,
                project_root / "configs" / "transfer-from-board.slice-state.json",
            )

    async def test_rejects_an_alternative_configured_data_output(self):
        with tempfile.TemporaryDirectory() as directory:
            config_path = Path(directory) / "config.json"
            config_path.write_text(json.dumps({
                "boards": [{"name": "board", "url": "https://example.test", "enabled": True}],
                "output": {"library_path": str(Path(directory) / "other")},
            }))
            with patch.object(sys, "argv", ["transfer_from_board.py", str(config_path)]):
                with patch.object(transfer.TransferBoardBlocks, "process_boards", new_callable=AsyncMock) as process:
                    with self.assertRaises(SystemExit) as error:
                        await transfer.main()
            self.assertEqual(error.exception.code, 1)
            process.assert_not_awaited()
            self.assertFalse((Path(directory) / "other").exists())

    async def test_extracts_short_blocks_and_skips_empty_editors(self):
        page = MagicMock()
        page.goto = AsyncMock()
        page.wait_for_timeout = AsyncMock()
        page.locator.return_value.first.wait_for = AsyncMock()
        page.get_by_text.return_value.first.is_visible = AsyncMock(return_value=False)
        page.query_selector_all = AsyncMock(return_value=[
            SimpleNamespace(
                input_value=AsyncMock(return_value=value),
                is_enabled=AsyncMock(return_value=True),
            )
            for value in ("a", "12345678", "123456789", "", "  \n")
        ])
        browser = SimpleNamespace(
            new_context=AsyncMock(return_value=SimpleNamespace(
                new_page=AsyncMock(return_value=page)
            )),
            close=AsyncMock(),
        )
        playwright = SimpleNamespace(chromium=SimpleNamespace(
            launch=AsyncMock(return_value=browser)
        ))
        context = MagicMock()
        context.__aenter__ = AsyncMock(return_value=playwright)
        context.__aexit__ = AsyncMock(return_value=None)

        with tempfile.TemporaryDirectory() as directory, patch.object(transfer, "DATA_OUTPUT_PATH", Path(directory)):
            state_path = Path(directory) / "state.json"
            state_path.write_text("{}")
            manager = transfer.TransferBoardBlocks(state_path)
            with patch.object(transfer, "async_playwright", return_value=context):
                blocks = await manager.extract_blocks_from_board("https://example.test")
            browser.new_context.assert_awaited_once_with(storage_state=str(state_path))

        self.assertEqual([block["content"] for block in blocks], [
            "a", "12345678", "123456789"
        ])
        self.assertEqual([block["index"] for block in blocks], [0, 1, 2])

    async def test_validates_all_boards_before_removing_any(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(transfer, "DATA_OUTPUT_PATH", Path(directory)):
            manager = transfer.TransferBoardBlocks()
            manager.extract_blocks_from_board = AsyncMock(side_effect=[
                [{"index": 0, "content": "a"}],
                [{"index": 0, "content": "b"}],
            ])
            events = []
            validate = manager.validate_file

            def record_validation(path, content, counter):
                events.append(("validate", content))
                return validate(path, content, counter)

            async def record_removal(url, blocks):
                events.append(("remove", blocks[0]["content"]))
                return True

            manager.validate_file = record_validation
            manager.remove_validated_blocks_from_board = record_removal
            with patch.object(transfer.subprocess, "run"):
                await manager.process_boards({"first": "url1", "second": "url2"})

            self.assertEqual(events, [
                ("validate", "a"), ("validate", "b"),
                ("remove", "a"), ("remove", "b"),
            ])
            self.assertEqual(len(list(Path(directory).glob("*.md"))), 2)

    async def test_validation_failure_prevents_all_removal(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(transfer, "DATA_OUTPUT_PATH", Path(directory)):
            manager = transfer.TransferBoardBlocks()
            manager.extract_blocks_from_board = AsyncMock(side_effect=[
                [{"index": 0, "content": "a"}],
                [{"index": 0, "content": "b"}],
            ])
            manager.validate_file = MagicMock(side_effect=[True, False])
            manager.remove_validated_blocks_from_board = AsyncMock()
            with self.assertRaisesRegex(RuntimeError, "nenhum bloco foi removido"):
                await manager.process_boards({"first": "url1", "second": "url2"})
            manager.remove_validated_blocks_from_board.assert_not_awaited()
            self.assertEqual(len(list(Path(directory).glob("*.md"))), 2)

    async def test_extraction_failure_prevents_all_removal(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(transfer, "DATA_OUTPUT_PATH", Path(directory)):
            manager = transfer.TransferBoardBlocks()
            manager.extract_blocks_from_board = AsyncMock(side_effect=[
                [{"index": 0, "content": "a"}],
                RuntimeError("board unavailable"),
            ])
            manager.remove_validated_blocks_from_board = AsyncMock()
            with self.assertRaisesRegex(RuntimeError, "board unavailable"):
                await manager.process_boards({"first": "url1", "second": "url2"})
            manager.remove_validated_blocks_from_board.assert_not_awaited()

    async def test_removal_handles_card_indexes_shifting(self):
        values = ["first", "second"]
        removed = []

        class Textarea:
            def __init__(self, index):
                self.index = index

            async def input_value(self):
                return values[self.index]

            async def is_enabled(self):
                return True

            async def is_editable(self):
                return True

            async def click(self):
                pass

            async def press(self, key):
                if key == "Backspace":
                    removed.append(values[self.index])
                    values[self.index] = ""

            async def evaluate(self, expression):
                values.pop(self.index)

        class Locator:
            async def count(self):
                return len(values)

            def nth(self, index):
                return Textarea(index)

            async def evaluate_all(self, expression):
                return values.copy()

        page = SimpleNamespace(
            goto=AsyncMock(), wait_for_timeout=AsyncMock(), reload=AsyncMock(),
            locator=lambda selector: Locator(),
        )
        browser = SimpleNamespace(
            new_context=AsyncMock(return_value=SimpleNamespace(
                new_page=AsyncMock(return_value=page)
            )),
            close=AsyncMock(),
        )
        playwright = SimpleNamespace(chromium=SimpleNamespace(
            launch=AsyncMock(return_value=browser)
        ))
        context = MagicMock()
        context.__aenter__ = AsyncMock(return_value=playwright)
        context.__aexit__ = AsyncMock(return_value=None)

        with tempfile.TemporaryDirectory() as directory, patch.object(transfer, "DATA_OUTPUT_PATH", Path(directory)):
            state_path = Path(directory) / "state.json"
            state_path.write_text("{}")
            manager = transfer.TransferBoardBlocks(state_path)
            with patch.object(transfer, "async_playwright", return_value=context):
                result = await manager.remove_validated_blocks_from_board("url", [
                    {"index": 0, "content": "first"},
                    {"index": 1, "content": "second"},
                ])
            browser.new_context.assert_awaited_once_with(storage_state=str(state_path))

        self.assertTrue(result)
        self.assertEqual(removed, ["second", "first"])
        self.assertEqual(values, [])

    async def test_missing_session_fails_before_creating_a_browser_context(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(transfer, "DATA_OUTPUT_PATH", Path(directory)):
            manager = transfer.TransferBoardBlocks(Path(directory) / "missing.json")
            browser = SimpleNamespace(new_context=AsyncMock())
            with self.assertRaisesRegex(FileNotFoundError, "Estado da sessão Slice ausente"):
                await manager.new_context(browser)
            browser.new_context.assert_not_awaited()

    async def test_terms_prompt_stops_extraction(self):
        page = MagicMock()
        page.goto = AsyncMock()
        page.wait_for_timeout = AsyncMock()
        page.locator.return_value.first.wait_for = AsyncMock()
        page.get_by_text.return_value.first.is_visible = AsyncMock(return_value=True)
        page.query_selector_all = AsyncMock()
        browser = SimpleNamespace(
            new_context=AsyncMock(return_value=SimpleNamespace(
                new_page=AsyncMock(return_value=page)
            )),
            close=AsyncMock(),
        )
        context = MagicMock()
        context.__aenter__ = AsyncMock(return_value=SimpleNamespace(
            chromium=SimpleNamespace(launch=AsyncMock(return_value=browser))
        ))
        context.__aexit__ = AsyncMock(return_value=None)
        with tempfile.TemporaryDirectory() as directory, patch.object(transfer, "DATA_OUTPUT_PATH", Path(directory)):
            state_path = Path(directory) / "state.json"
            state_path.write_text("{}")
            manager = transfer.TransferBoardBlocks(state_path)
            with patch.object(transfer, "async_playwright", return_value=context):
                with self.assertRaisesRegex(RuntimeError, "solicita aceite dos termos"):
                    await manager.extract_blocks_from_board("https://example.test")
            page.query_selector_all.assert_not_awaited()


if __name__ == "__main__":
    unittest.main()
