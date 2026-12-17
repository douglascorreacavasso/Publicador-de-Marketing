import hashlib
import json
import shutil
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch
from app.inspecao_ffprobe import inspecionar

class TestFFprobe(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name)
        p = self.root / "som.wav"
        with wave.open(str(p),"wb") as f:
            f.setparams((1,2,8000,0,"NONE","not compressed"))
            f.writeframes(b"\x00\x00" * 800)
        data = p.read_bytes()
        self.manifest = {"schema":"MediaManifest/1","assets":[{"path":"som.wav","kind":"audio",
                         "sha256":hashlib.sha256(data).hexdigest(),"bytes":len(data),"rights_ref":"fixture"}]}
    def test_ausente(self):
        with patch("app.inspecao_ffprobe.shutil.which",return_value=None):
            with self.assertRaises(RuntimeError):
                inspecionar(self.root,self.manifest)
    @unittest.skipUnless(shutil.which("ffprobe"),"FFprobe não instalado")
    def test_audio_real(self):
        r = inspecionar(self.root,self.manifest)
        self.assertEqual(r["assets"][0]["streams"][0]["codec_type"],"audio")
        self.assertFalse(r["publicado"])
