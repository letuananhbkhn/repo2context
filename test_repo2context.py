import tempfile
import unittest
from pathlib import Path

import repo2context as r2c


class TestRepo2Context(unittest.TestCase):
    def test_secret_redaction(self) -> None:
        sample = (
            "OPENAI=sk-1234567890abcdefghijklmnop\n"
            "GH=ghp_1234567890abcdefghij123456\n"
            "api_key = 'supersecretvalue123'\n"
            "normal_var = 42\n"
        )
        redacted, hits = r2c.redact_secrets(sample)
        self.assertGreaterEqual(hits, 3)
        self.assertNotIn("sk-1234567890", redacted)
        self.assertNotIn("ghp_1234567890", redacted)
        self.assertNotIn("supersecretvalue123", redacted)
        self.assertIn("normal_var = 42", redacted)

    def test_collect_excludes_env_and_binary(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "app.py").write_text("print('hello')\n", encoding="utf-8")
            (root / ".env").write_text("SECRET=1234567890\n", encoding="utf-8")
            (root / "data.bin").write_bytes(b"\x00\x01\x02\x03")
            (root / "node_modules").mkdir()
            (root / "node_modules" / "lib.js").write_text("export {};\n", encoding="utf-8")

            files = r2c.collect_files(root)
            paths = [f.rel_path for f in files]
            self.assertEqual(paths, ["app.py"])

    def test_render_markdown_and_xml(self) -> None:
        files = [r2c.PackedFile(rel_path="main.py", content="x = 1\n", tokens=2, redactions=0)]
        md = r2c.render_markdown("demo", files)
        xml = r2c.render_xml("demo", files)
        self.assertIn("# Codebase Context: `demo`", md)
        self.assertIn("```python", md)
        self.assertIn('<codebase name="demo"', xml)
        self.assertIn('<file path="main.py"', xml)

    def test_cli_output_and_max_tokens(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.py").write_text("x = 'hello world' * 20\n", encoding="utf-8")
            out_file = root / "out" / "context.md"

            rc = r2c.main([str(root), "-o", str(out_file), "-f", "md"])
            self.assertEqual(rc, 0)
            self.assertTrue(out_file.exists())
            self.assertIn("a.py", out_file.read_text(encoding="utf-8"))

            rc_limit = r2c.main([str(root), "--max-tokens", "5"])
            self.assertEqual(rc_limit, 2)


if __name__ == "__main__":
    unittest.main()
