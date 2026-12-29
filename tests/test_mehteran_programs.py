"""The programs that start MCP servers (programs.py): what is missing, the install with sums, and the answer that lets the page offer it."""

import hashlib
import io
import os
import sys
import tarfile
import zipfile
from pathlib import Path
from unittest import mock

from mehteran import chat_routes, connections, localtools, paths, programs
from mehteran.engine import RunError
from mehteran.http_errors import HTTPError
from tests.mehteran_support import HomeCase


class ProgramTests(HomeCase):
    def setUp(self):
        super().setUp()
        self.bin = self.home / "bin"
        self.bin.mkdir(parents=True)
        for patch in (mock.patch.dict(os.environ, {"PATH": str(self.bin), "MEHTERAN_RUNTIME_ROOT": str(self.home / "code")}),
                      mock.patch.object(programs, "_version", lambda path, changed: f"{self.major}.1.0")):
            patch.start()
            self.addCleanup(patch.stop)
        self.major = 24

    def put(self, *names, folder=None):
        for name in names:
            path = (folder or self.bin) / localtools.exe(name)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("", encoding="utf-8")
            path.chmod(0o755)

    def test_what_is_missing(self):
        self.assertEqual([programs.brings([name, "x"]) for name in ("uvx", "npx", "npx.cmd", "docker", "/opt/x/npx")], [True, True, True, False, False])
        self.assertEqual((programs.status()["installed"], programs.status()["download_size"]), (False, sum(programs.SIZES.values())))
        self.put("uv", "uvx", "node")
        self.assertEqual((programs.brings(["uvx"]), programs.brings(["npx"])), (False, True), "node without npx")
        self.put("npx")
        self.assertFalse(programs.brings(["npx"]))
        self.assertTrue(programs.status()["installed"])
        self.major = 12
        self.assertTrue(programs.brings(["npx"]), "too old")

    def archive(self):
        """The release of uv for this computer, with empty programs."""
        name, files, out = programs.FILES[localtools.platform_key()][0], [localtools.exe("uv"), localtools.exe("uvx")], io.BytesIO()
        if name.endswith(".zip"):
            with zipfile.ZipFile(out, "w") as z:
                for file in files:
                    z.writestr(file, "x")
        else:
            with tarfile.open(fileobj=out, mode="w:gz") as tar:
                for file in files:
                    info = tarfile.TarInfo(f"{name.removesuffix('.tar.gz')}/{file}")
                    info.size, info.mode = 1, 0o755
                    tar.addfile(info, io.BytesIO(b"x"))
        return name, out.getvalue()

    def test_only_what_is_missing_is_installed_and_checked(self):
        name, data = self.archive()
        urls, nodes = [], []

        def download(url, dest):
            urls.append(url)
            Path(dest).write_bytes(data)

        def node(root):
            nodes.append(root)
            self.put("node", "npx", folder=programs.runtime.node_bin_dir(root))
        with mock.patch.object(programs.runtime, "_download", download), mock.patch.object(programs.runtime, "install_node", node):
            with self.assertRaises(localtools.ToolError):
                programs.install()  # not the published sum
            self.assertEqual((nodes, (paths.runtime() / "uv").exists()), ([], False))
            with mock.patch.dict(programs.FILES, {localtools.platform_key(): (name, hashlib.sha256(data).hexdigest())}):
                programs.install()
        self.assertEqual((urls, nodes), ([programs.RELEASE + name] * 2, [paths.runtime().parent]))
        self.assertTrue((paths.runtime() / "uv" / localtools.exe("uvx")).is_file())
        self.assertIn(paths.runtime() / "uv", programs.runtime.bin_dirs(paths.runtime().parent))

    def test_a_connection_without_its_program(self):
        with self.assertRaises(HTTPError) as caught:
            chat_routes._checked(lambda: connections.add(self.home, server="npx -y @o/files"))
        self.assertEqual((caught.exception.code, "needs npx" in str(caught.exception)), (424, True))
        with self.assertRaises(RunError) as other:
            connections.add(self.home, server="docker run x")
        self.assertEqual((type(other.exception), "needs docker" in str(other.exception)), (RunError, True))
        self.assertEqual(connections.load(self.home), [])
        with self.assertRaises(RunError) as ended:
            connections.add(self.home, server=f"{sys.executable} -c 'import sys; sys.exit(3)'")
        self.assertNotIsInstance(ended.exception, connections.NoProgram)
