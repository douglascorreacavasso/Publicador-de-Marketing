import hashlib
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from app.editorial import Editorial, criar_rascunho

class TestEditorial(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.db = self.root / "editorial.sqlite"
        self.q = Editorial(self.db)
        self.data = b"imagem sintetica"
        (self.root / "arte.png").write_bytes(self.data)
        self.m = {"schema":"MediaManifest/1","assets":[{"path":"arte.png","kind":"image",
                   "sha256":hashlib.sha256(self.data).hexdigest(),"bytes":len(self.data),"rights_ref":"fixture"}]}
    def draft(self, **kw):
        p = dict(campanha="campanha", intencao="i1", canal="Instagram", conta="loja",
                 horario="2026-12-20T10:00:00-03:00", legenda="Texto autorizado",
                 root=self.root, manifest=self.m)
        p.update(kw)
        return criar_rascunho(**p)
    def test_fluxo_completo(self):
        d = self.draft()
        ident = self.q.registrar(d, self.root)
        self.assertEqual(Editorial(self.db).registrar(d, self.root), ident)
        self.assertEqual(len(self.q.agenda("2026-12-20T00:00:00+00:00", "2026-12-21T00:00:00+00:00")), 1)
        with self.assertRaises(ValueError):
            self.q.exportar_assistido(ident, self.root / "p.zip", root=self.root)
        self.q.enviar_revisao(ident)
        self.q.aprovar_editorial(ident, ident, root=self.root)
        self.q.agendar_editorial(ident)
        result = self.q.exportar_assistido(ident, self.root / "p.zip", root=self.root)
        self.assertFalse(result["publicado"])
        with zipfile.ZipFile(self.root / "p.zip") as z:
            self.assertEqual(z.read("midias/arte.png"), self.data)
            self.assertEqual(json.loads(z.read("manifesto.json"))["job_id"], ident)
        self.assertEqual([r["state"] for r in self.q.historico(ident)], ["draft","review","approved","scheduled","exported_local"])
        with self.assertRaises(ValueError):
            self.q.exportar_assistido(ident, self.root / "outro.zip", root=self.root)
    def test_edicao_e_adulteracao(self):
        ident = self.q.registrar(self.draft(), self.root)
        with self.assertRaises(ValueError):
            self.q.registrar(self.draft(legenda="Mudança"), self.root)
        with self.assertRaises(ValueError):
            self.q.aprovar_editorial(ident, "outro", root=self.root)
        self.q.enviar_revisao(ident)
        self.q.aprovar_editorial(ident, ident, root=self.root)
        self.q.agendar_editorial(ident)
        (self.root / "arte.png").write_bytes(b"x" * len(self.data))
        with self.assertRaises(ValueError):
            self.q.exportar_assistido(ident, self.root / "p.zip", root=self.root)
        self.assertFalse((self.root / "p.zip").exists())
        self.assertEqual(self.q.obter(ident)["state"], "scheduled")
    def test_colisao_arquivo_e_cancelamento(self):
        ident = self.q.registrar(self.draft(manifest=None))
        self.q.enviar_revisao(ident)
        self.q.aprovar_editorial(ident, ident)
        self.q.agendar_editorial(ident)
        dest = self.root / "p.zip"
        dest.write_bytes(b"preservar")
        with self.assertRaises(FileExistsError):
            self.q.exportar_assistido(ident, dest)
        self.assertEqual(dest.read_bytes(), b"preservar")
        self.q.cancelar_editorial(ident)
        self.assertEqual(self.q.obter(ident)["state"], "cancelled")
    def test_fuso_e_filtro(self):
        with self.assertRaises(ValueError):
            self.draft(horario="2026-12-20T10:00:00")
        self.q.registrar(self.draft(manifest=None))
        self.assertEqual(self.q.agenda("2026-12-20T00:00:00+00:00","2026-12-21T00:00:00+00:00","X"), [])
    def test_reagendamento_invalida_aprovacao(self):
        ident = self.q.registrar(self.draft(manifest=None))
        with self.assertRaises(ValueError):
            self.q.aprovar_editorial(ident, ident)
        self.q.enviar_revisao(ident)
        self.q.aprovar_editorial(ident, ident)
        self.q.agendar_editorial(ident)
        new = self.q.reagendar(ident,"2026-12-23T13:00:00+00:00")
        self.assertNotEqual(new,ident)
        self.assertEqual(self.q.obter(ident)["state"],"superseded")
        self.assertEqual(self.q.obter(new)["state"],"draft")
        self.assertIsNone(self.q.obter(new)["approved_hash"])
        self.assertEqual([x["id"] for x in self.q.linhagem(new)],[new,ident])
        self.assertEqual(len(self.q.agenda("2026-12-20T00:00:00+00:00","2026-12-24T00:00:00+00:00")),1)
        with self.assertRaises(ValueError):
            self.q.exportar_assistido(new,self.root/"new.zip")
