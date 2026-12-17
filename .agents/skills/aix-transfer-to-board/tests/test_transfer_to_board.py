import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import transfer_to_board as transfer


class TransferToBoardTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "source"
        self.source.mkdir()
        self.output = self.root / "data_output"
        self.output.mkdir()
        self.patcher = patch.object(sys.modules["transfer_from_board"], "DATA_OUTPUT_PATH", self.output)
        self.patcher.start()
        self.addCleanup(self.patcher.stop)
        self.parser = transfer.TransferBoardBlocks()

    def test_recursive_hidden_empty_and_roundtrip(self):
        (self.source / ".hidden").mkdir()
        (self.source / ".hidden" / " first.md").write_bytes(b"\nbody\n\n")
        (self.source / "empty").write_bytes(b"")
        (self.source / "link").symlink_to(self.source / "empty")
        (self.source / "loop").symlink_to(self.source, target_is_directory=True)
        files = transfer.collect_files(self.source, self.parser)
        self.assertEqual([str(item.relative) for item in files], [".hidden/ first.md", "empty"])
        for item in files:
            path = self.parser.create_file(1, item.card)
            self.assertEqual(path, self.output / item.relative)
            self.assertEqual(path.read_bytes(), item.path.read_bytes())
            self.assertTrue(self.parser.validate_file(path, item.card, 1))

    def test_rejects_non_utf8_cr_and_nul_before_transfer(self):
        for data in (b"\xff", b"first\r\nsecond", b"a\0b"):
            with self.subTest(data=data):
                (self.source / "invalid").write_bytes(data)
                with self.assertRaises(ValueError):
                    transfer.collect_files(self.source, self.parser)

    def test_rejects_ambiguous_roundtrip_folder_and_filename(self):
        (self.source / "data_output" / "nested").mkdir(parents=True)
        (self.source / "data_output" / "nested" / "test").write_text("a")
        with self.assertRaisesRegex(ValueError, "reconstruído"):
            transfer.collect_files(self.source, self.parser)
        (self.source / "data_output" / "nested" / "test").unlink()
        (self.source / "bad\\name").write_text("a")
        with self.assertRaisesRegex(ValueError, "representável"):
            transfer.collect_files(self.source, self.parser)

    def test_reconcile_identical_conflicting_and_duplicate_cards(self):
        (self.source / "a").write_text("text\n")
        source = transfer.collect_files(self.source, self.parser)[0]
        alternate = "filename: a\nfolder: .\n---\ntext\n"
        self.assertEqual(transfer.reconcile([source], {"one": [alternate]}, self.parser), {source.relative})
        with self.assertRaisesRegex(RuntimeError, "Conflito"):
            transfer.reconcile([source], {"one": [alternate.replace("text", "changed")]}, self.parser)
        with self.assertRaisesRegex(RuntimeError, "duplicadas"):
            transfer.reconcile([source], {"one": [alternate], "two": [source.card]}, self.parser)

    def test_source_change_is_detected(self):
        path = self.source / "a"
        path.write_text("before")
        source = transfer.collect_files(self.source, self.parser)[0]
        path.write_text("after")
        with self.assertRaisesRegex(RuntimeError, "mudou"):
            transfer.assert_unchanged(source)

    def test_existing_named_output_symlink_cannot_escape_destination(self):
        outside = self.root / "outside"
        outside.mkdir()
        (self.output / "link").symlink_to(outside, target_is_directory=True)
        (self.source / "link").mkdir()
        (self.source / "link" / "a").write_text("data")
        with self.assertRaisesRegex(ValueError, "dentro"):
            transfer.collect_files(self.source, self.parser)

    def test_legacy_folder_prefix_is_rejected_after_project_rename(self):
        project_output = self.root / "PromptStore" / "data_output"
        with patch.object(sys.modules["transfer_from_board"], "DATA_OUTPUT_PATH", project_output):
            parser = transfer.TransferBoardBlocks()
            (self.source / "Transfer" / "data_output").mkdir(parents=True)
            (self.source / "Transfer" / "data_output" / "a").write_text("data")
            with self.assertRaisesRegex(ValueError, "Atualize o caminho antigo"):
                transfer.collect_files(self.source, parser)

    def test_loads_enabled_boards_and_rejects_duplicates(self):
        config = self.root / "config.json"
        config.write_text(json.dumps({"boards": [
            {"name": "one", "url": "https://example.test/1", "enabled": True},
            {"name": "off", "url": "https://example.test/2", "enabled": False},
        ]}))
        self.assertEqual(transfer.load_boards(config), [("one", "https://example.test/1")])
        config.write_text(json.dumps({"boards": [
            {"name": "one", "url": "url", "enabled": True},
            {"name": "two", "url": "url", "enabled": True},
        ]}))
        with self.assertRaisesRegex(ValueError, "duplicado"):
            transfer.load_boards(config)


class WorkflowTests(unittest.IsolatedAsyncioTestCase):
    async def test_missing_project_directory_stops_before_browser_or_creation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source"
            source.mkdir()
            configs = root / "configs"
            configs.mkdir()
            (configs / "config.json").write_text(json.dumps({"boards": []}))
            state = configs / "state.json"
            state.write_text("{}")
            output = root / "data_output"
            with patch.object(transfer, "PROJECT_ROOT", root):
                with patch.object(sys.modules["transfer_from_board"], "DATA_OUTPUT_PATH", output):
                    with patch.object(transfer, "CONFIG", configs / "config.json"):
                        with patch.object(transfer, "STATE", state):
                            with patch.object(transfer, "async_playwright") as playwright:
                                with self.assertRaisesRegex(FileNotFoundError, "data_output"):
                                    await transfer.transfer(source)
            self.assertFalse(output.exists())
            playwright.assert_not_called()

    async def test_missing_source_directory_stops_before_browser(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "configs").mkdir()
            output = root / "data_output"
            output.mkdir()
            config = root / "configs" / "config.json"
            config.write_text(json.dumps({"boards": []}))
            state = root / "configs" / "state.json"
            state.write_text("{}")
            with patch.object(transfer, "PROJECT_ROOT", root):
                with patch.object(sys.modules["transfer_from_board"], "DATA_OUTPUT_PATH", output):
                    with patch.object(transfer, "async_playwright") as playwright:
                        with self.assertRaisesRegex(FileNotFoundError, "origem"):
                            await transfer.transfer(root / "missing", config, state)
            self.assertFalse((root / "missing").exists())
            playwright.assert_not_called()

    async def test_preflight_invalid_file_never_opens_browser(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "bad").write_bytes(b"\xff")
            with patch.object(transfer, "async_playwright") as playwright:
                with self.assertRaisesRegex(ValueError, "UTF-8"):
                    await transfer.transfer(root)
            playwright.assert_not_called()

    async def test_uncertain_upload_is_reported_without_claiming_success(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source"
            source.mkdir()
            (source / "a").write_text("a")
            output = root / "output"
            output.mkdir()
            state = root / "state.json"
            state.write_text("{}")
            page = SimpleNamespace(reload=AsyncMock(), wait_for_timeout=AsyncMock())
            context = SimpleNamespace(new_page=AsyncMock(return_value=page))
            browser = SimpleNamespace(new_context=AsyncMock(return_value=context), close=AsyncMock())
            playwright = SimpleNamespace(chromium=SimpleNamespace(launch=AsyncMock(return_value=browser)))
            manager = MagicMock()
            manager.__aenter__ = AsyncMock(return_value=playwright)
            manager.__aexit__ = AsyncMock(return_value=False)
            errors = io.StringIO()
            with patch.object(sys.modules["transfer_from_board"], "DATA_OUTPUT_PATH", output), \
                    patch.object(transfer, "load_boards", return_value=[("one", "url")]), \
                    patch.object(transfer, "async_playwright", return_value=manager), \
                    patch.object(transfer, "open_board", new_callable=AsyncMock), \
                    patch.object(transfer, "snapshot", new_callable=AsyncMock, return_value=[]), \
                    patch.object(transfer, "find_position", new_callable=AsyncMock, return_value=(200, 200)), \
                    patch.object(transfer, "add_card", new_callable=AsyncMock, side_effect=RuntimeError("failed")), \
                    contextlib.redirect_stderr(errors):
                with self.assertRaisesRegex(RuntimeError, "Envio incerto"):
                    await transfer.transfer(source, state_path=state)
            self.assertIn("a: envio incerto; verificar quadro", errors.getvalue())
            self.assertEqual((source / "a").read_text(), "a")

    async def test_distributes_and_reconciles_on_second_run(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source"
            source.mkdir()
            (source / "a").write_text("a")
            (source / "b").write_text("b")
            output = root / "output"
            output.mkdir()
            state = root / "state.json"
            state.write_text("{}")
            pages = [
                SimpleNamespace(values=[], reload=AsyncMock(), wait_for_timeout=AsyncMock())
                for _ in range(2)
            ]
            context = SimpleNamespace(new_page=AsyncMock(side_effect=pages))
            browser = SimpleNamespace(new_context=AsyncMock(return_value=context), close=AsyncMock())
            playwright = SimpleNamespace(chromium=SimpleNamespace(launch=AsyncMock(return_value=browser)))
            manager = MagicMock()
            manager.__aenter__ = AsyncMock(return_value=playwright)
            manager.__aexit__ = AsyncMock(return_value=False)

            async def add(page, content, position):
                page.values.append(content)

            with patch.object(sys.modules["transfer_from_board"], "DATA_OUTPUT_PATH", output), \
                    patch.object(transfer, "load_boards", return_value=[("one", "url1"), ("two", "url2")]), \
                    patch.object(transfer, "async_playwright", return_value=manager), \
                    patch.object(transfer, "open_board", new_callable=AsyncMock), \
                    patch.object(transfer, "snapshot", new_callable=AsyncMock,
                                 side_effect=lambda page: page.values.copy()), \
                    patch.object(transfer, "find_position", new_callable=AsyncMock, return_value=(200, 200)), \
                    patch.object(transfer, "add_card", new_callable=AsyncMock, side_effect=add) as add_card:
                await transfer.transfer(source, state_path=state)
                self.assertEqual([len(page.values) for page in pages], [1, 1])
                context.new_page.side_effect = pages
                await transfer.transfer(source, state_path=state)
                self.assertEqual(add_card.await_count, 2)


if __name__ == "__main__":
    unittest.main()
