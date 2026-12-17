import hashlib
import tempfile
import unittest
from pathlib import Path
from app.preflight_midia import preflight

class TestPreflightMidia(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.data = b"fixture sintetica; nao e imagem decodificavel"
        (self.root / "arte.png").write_bytes(self.data)
        self.item = {"path": "arte.png", "kind": "image", "bytes": len(self.data),
                     "sha256": hashlib.sha256(self.data).hexdigest(), "rights_ref": "fixture-local"}
        self.manifest = {"schema": "MediaManifest/1", "assets": [self.item]}
    def test_integridade(self):
        r = preflight(self.root, self.manifest)
        self.assertEqual(r["total_bytes"], len(self.data))
        self.assertFalse(r["publicado"])
    def test_adulterado(self):
        (self.root / "arte.png").write_bytes(b"x" * len(self.data))
        with self.assertRaises(ValueError):
            preflight(self.root, self.manifest)
    def test_caminhos_inseguros(self):
        for path in ("../arte.png", "/arte.png", "C:/arte.png", "x\\arte.png", "NUL.png"):
            with self.subTest(path=path):
                self.item["path"] = path
                with self.assertRaises(ValueError):
                    preflight(self.root, self.manifest)
    def test_direitos_e_tipo(self):
        for field, bad in (("rights_ref", ""), ("kind", "video"), ("bytes", True)):
            with self.subTest(field=field):
                original = self.item[field]
                self.item[field] = bad
                with self.assertRaises(ValueError):
                    preflight(self.root, self.manifest)
                self.item[field] = original
    def test_limite(self):
        with self.assertRaises(ValueError):
            preflight(self.root, self.manifest, max_bytes=1)
    def test_duplicado(self):
        self.manifest["assets"].append(dict(self.item))
        with self.assertRaises(ValueError):
            preflight(self.root, self.manifest)
    def test_link(self):
        try:
            (self.root / "link.png").symlink_to(self.root / "arte.png")
        except (OSError, NotImplementedError):
            self.skipTest("Criação de symlink não permitida")
        self.item["path"] = "link.png"
        with self.assertRaises(ValueError):
            preflight(self.root, self.manifest)

if __name__ == "__main__":
    unittest.main()
