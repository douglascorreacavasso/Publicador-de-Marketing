import unittest,tempfile,json,hashlib,concurrent.futures
from pathlib import Path
from app.fila_v3 import Fila
class TestFilaV3(unittest.TestCase):
 def draft(self):
  r={"schema":"PublicationDraft/2","estado":"rascunho","aprovado":False,"agendamento":"2026-12-17T12:00:00-03:00","canal":"teste","conta":"teste"}
  r["chave_idempotencia"]=hashlib.sha256(json.dumps(r,sort_keys=True,ensure_ascii=False).encode()).hexdigest();return r
 def test_replay_and_reservation(self):
  with tempfile.TemporaryDirectory() as t:
   path=Path(t)/"fila.db";q=Fila(path);d=self.draft();ident=q.importar(d)
   for _ in range(100):self.assertEqual(q.importar(d),ident)
   self.assertEqual(len(q.listar()),1);self.assertIsNone(q.reservar("2026-12-17T16:00:00+00:00"))
   with self.assertRaises(ValueError):q.aprovar(ident,"wrong")
   q.aprovar(ident,ident);self.assertIsNone(q.reservar("2026-12-17T14:59:00+00:00"))
   def reserve(_):return Fila(path).reservar("2026-12-17T16:00:00+00:00")
   with concurrent.futures.ThreadPoolExecutor(max_workers=5) as p:r=list(p.map(reserve,range(10)))
   self.assertEqual(sum(x is not None for x in r),1);q.incerto(ident);self.assertIsNone(q.reservar("2026-12-18T00:00:00+00:00"))
   self.assertEqual(Fila(path).obter(ident)["state"],"uncertain")
 def test_tamper(self):
  with tempfile.TemporaryDirectory() as t:
   d=self.draft();d["conta"]="outra"
   with self.assertRaises(ValueError):Fila(Path(t)/"db").importar(d)
