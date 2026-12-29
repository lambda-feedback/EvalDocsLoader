from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase

from evaldocsloader.loader_base import FunctionConfig
from evaldocsloader.loader_fetch import FetchDocsJob


class FetchLinksTest(TestCase):
    def fetch(self, files):
        calls = Counter()

        def get_contents(path):
            calls[path] += 1
            return SimpleNamespace(path=path, decoded_content=files[path])

        repo = SimpleNamespace(
            name="example", html_url="https://example.org/repo",
            default_branch="main", get_contents=get_contents,
        )
        with TemporaryDirectory() as directory:
            base = Path(directory) / "dev_eval_function_docs"
            base.mkdir()
            job = FetchDocsJob("dev", repo, {}, FunctionConfig("sample", "docs"), directory)
            bundle = job.fetch()
            paths = [Path(directory) / f.file_path for f in [bundle.main, *bundle.supplementary]]
            output = {p.relative_to(base).as_posix(): p.read_bytes() for p in paths}
        return output, calls

    def test_shared_pages_and_cycles(self):
        files = {
            "docs/dev.md": b"[Two](two.md) [Three](three.md)",
            "docs/two.md": b"[Three](three.md) [Back](dev.md)",
            "docs/three.md": b"[Two](./two.md)",
        }
        output, calls = self.fetch(files)
        self.assertIn(b"[Three](three.md)", output["sample/two.md"])
        self.assertIn(b"[Two](sample/two.md)", output["sample.md"])
        self.assertIn(b"[Back](../sample.md)", output["sample/two.md"])
        self.assertIn(b"[Two](two.md)", output["sample/three.md"])
        for path in files:
            self.assertEqual(calls[path], 1, path)

    def test_nested_links_and_fragments(self):
        files = {
            "docs/dev.md": b"[Guide](guides/start.md#top)",
            "docs/guides/start.md": (
                b"![Icon](img/icon.png)\n\n[Help](../help.md?lang=en#intro)\n\n"
                b"[Top](#top)\n\n[Site](https://example.org/)"
            ),
            "docs/guides/img/icon.png": b"icon",
            "docs/help.md": b"Help",
        }
        output, calls = self.fetch(files)
        self.assertIn("sample/guides__start.md", output)
        self.assertIn(b"[Guide](sample/guides__start.md#top)", output["sample.md"])
        guide = output["sample/guides__start.md"]
        self.assertIn(b"![Icon](guides__img__icon.png)", guide)
        self.assertIn(b"[Help](help.md?lang=en#intro)", guide)
        self.assertIn(b"[Top](#top)", guide)
        self.assertIn(b"[Site](https://example.org/)", guide)
        self.assertEqual(output["sample/guides__img__icon.png"], b"icon")
        self.assertEqual(set(calls), set(files) | {"eval_tests.yaml"})

    def test_shared_page_uses_shortest_path_for_depth_limit(self):
        # Visiting shared.md via the long chain first would leave its child out.
        files = {
            "docs/dev.md": b"[One](one.md) [Shared](shared.md)",
            "docs/one.md": b"[Two](two.md)",
            "docs/two.md": b"[Three](three.md)",
            "docs/three.md": b"[Shared](shared.md)",
            "docs/shared.md": b"[Child](child.md)",
            "docs/child.md": b"Child",
        }
        output, calls = self.fetch(files)
        self.assertIn("sample/child.md", output)
        self.assertEqual(calls["docs/shared.md"], 1)
