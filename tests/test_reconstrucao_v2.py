import unittest,tempfile,json,hashlib
from pathlib import Path
from app.pacote_v2 import preparar
class TestV2(unittest.TestCase):
 def test_package(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t); f=p/"arte.png"; f.write_bytes(b"sample"); m=p/"creative.json"
   m.write_text(json.dumps({"schema":"CreativePack/2","link":"https://example.org/p","legenda":"Teste","tags":[],"midias":[{"arquivo":f.name,"sha256":hashlib.sha256(f.read_bytes()).hexdigest()}]}))
   r=preparar(m,"canal","conta","2026-12-20T10:00:00-03:00")
   self.assertEqual(r,preparar(m,"canal","conta","2026-12-20T10:00:00-03:00")); self.assertFalse(r["aprovado"])
   f.write_bytes(b"changed")
   with self.assertRaises(ValueError): preparar(m,"canal","conta","2026-12-20T10:00:00-03:00")
