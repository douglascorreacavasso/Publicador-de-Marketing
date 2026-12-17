import tempfile
import unittest
from pathlib import Path
from app.preflight_midia import gerar_manifesto, preflight

class TestGerarManifesto(unittest.TestCase):
    def test_selecao(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            a = root / "foto.png"
            b = root / "video.mp4"
            a.write_bytes(b"foto")
            b.write_bytes(b"video")
            m = gerar_manifesto(root,[a,b],"autoria declarada")
            self.assertEqual([x["kind"] for x in m["assets"]],["image","video"])
            self.assertEqual(preflight(root,m)["total_bytes"],9)
            with self.assertRaises(ValueError):
                gerar_manifesto(root,[a,b],"",max_bytes=100)
            with self.assertRaises(ValueError):
                gerar_manifesto(root,[a,b],"autoria",max_bytes=4)
            with self.assertRaises(ValueError):
                gerar_manifesto(root,[a,a],"autoria")
    def test_fora_da_raiz(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            folder = root / "midias"
            folder.mkdir()
            file = root / "foto.png"
            file.write_bytes(b"foto")
            with self.assertRaises(ValueError):
                gerar_manifesto(folder,[file],"autoria")
