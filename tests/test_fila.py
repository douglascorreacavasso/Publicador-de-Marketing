import unittest,tempfile
from pathlib import Path
from app.fila import Fila,digest

def pedido():
    v={"titulo":"Copo","texto":"300 ml. Conheça.","estado":"rascunho"};v["id"]=digest(v)
    p={"tipo":"CreativePack","schema_version":"1.0","produto":{"id":"p","revisao":"r"},"receita_id":"faq","receita_versao":"1","variantes":[v]}
    p["pack_id"]=digest(p)
    return {"creative_pack":p,"variante_id":v["id"],"hash_aprovado":v["id"],"aprovado":True,
            "campanha":"c","intencao_id":"i","destino":"Instagram","conta_ref":"loja","agendado_em":"2026-12-20T10:00:00-03:00"}

class TestFila(unittest.TestCase):
    def test_persistencia(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"fila.sqlite";f=Fila(path);p=pedido();j=f.enfileirar(p)
            self.assertTrue(j["novo"]);self.assertFalse(Fila(path).enfileirar(p)["novo"])
            self.assertEqual(f.listar()[0]["job"]["agendado_em"],"2026-12-20T13:00:00+00:00")
            p["agendado_em"]="2026-12-21T10:00:00-03:00"
            with self.assertRaises(ValueError):f.enfileirar(p)
            dest=Path(d)/"job.json"
            self.assertFalse(f.exportar(j["job_id"],dest)["publicado"])
            with self.assertRaises(FileExistsError):f.exportar(j["job_id"],dest)
            with self.assertRaises(ValueError):f.cancelar(j["job_id"])
    def test_aprovacao_cancelamento(self):
        with tempfile.TemporaryDirectory() as d:
            f=Fila(Path(d)/"fila.sqlite");p=pedido();p["aprovado"]=False
            with self.assertRaises(ValueError):f.enfileirar(p)
            p=pedido();p["creative_pack"]["variantes"][0]["texto"]="alterado"
            with self.assertRaises(ValueError):f.enfileirar(p)
            j=f.enfileirar(pedido())
            f.cancelar(j["job_id"])
            with self.assertRaises(ValueError):f.exportar(j["job_id"],Path(d)/"x.json")
