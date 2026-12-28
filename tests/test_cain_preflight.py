import os,unittest,tempfile,sqlite3,json
from pathlib import Path
from contextlib import closing
from unittest.mock import patch
from app.cain_preflight import preflight,feedback,NS

TEXT='O copo tem vidro transparente. A base e redonda. Capacidade de trezentos ml. Consulte a ficha cadastrada.'
LIMIT=40
class CAIN(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.env=patch.dict(os.environ,{'ESPECIALISTA_DADOS':self.tmp.name});self.env.start()
 def tearDown(self):self.env.stop();self.tmp.cleanup()
 def test_adequado_and_baseline(self):
  with patch('app.cain_preflight.call',side_effect=AssertionError('CAIN not needed')):
   self.assertEqual(preflight('Copo de vidro.',LIMIT)['estado'],'adequado')
   self.assertEqual(preflight('Copo'+(' '*40)+'azul.',LIMIT)['estado'],'ajuste_baseline')
  self.assertFalse((Path(self.tmp.name)/NS/'cain24').exists())
 def test_split_and_feedback(self):
  r=preflight(TEXT,LIMIT,'qa');self.assertEqual(r['estado'],'propostas_caIN_r24');self.assertTrue(r['alternativas'])
  for a in r['alternativas']:
   self.assertEqual(' '.join(a['partes']),TEXT);self.assertTrue(all(len(x)<=LIMIT for x in a['partes']));self.assertFalse(a['publicado']);self.assertFalse(a['aprovado'])
  self.assertFalse(r['publicado']);self.assertFalse(r['aprovado'])
  self.assertEqual(feedback(r['alternativas'][0]['receipt'],True)['eventos'],1)
  with self.assertRaises(ValueError):feedback(r['alternativas'][0]['receipt'],False)
  r2=preflight(TEXT,LIMIT,'qa');self.assertEqual(r2['alternativas'][0]['target'],r['alternativas'][0]['target'])
  p=Path(self.tmp.name)/NS
  self.assertFalse((p/'fila.sqlite').exists());self.assertFalse((p/'editorial-v1.sqlite').exists())
  with closing(sqlite3.connect(p/'cain24'/'editorial.sqlite')) as db:
   self.assertEqual(db.execute('PRAGMA integrity_check').fetchone()[0],'ok')
   g=json.loads(db.execute('SELECT state FROM graphs').fetchone()[0]);self.assertEqual(sum(a['acertos'] for a in g['arestas'].values()),1)
 def test_abstain_without_safe_part_or_node(self):
  self.assertEqual(preflight('A'*80,LIMIT)['estado'],'bloqueado')
  with patch.dict(os.environ,{'CAIN_NODE':'missing_node_qa'}):self.assertEqual(preflight(TEXT,LIMIT)['estado'],'bloqueado')
  for n in (0,20001,True):
   with self.assertRaises(ValueError):preflight(TEXT,n)
if __name__=='__main__':unittest.main(verbosity=2)
