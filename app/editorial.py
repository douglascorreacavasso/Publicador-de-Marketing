"""Fluxo editorial local, usando a outbox V3 existente; sem rede ou credenciais."""
import hashlib
import json
import os
import tempfile
import zipfile
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from .fila_v3 import Fila, canonical, digest, utc
from .preflight_midia import preflight, _path

CANAIS = ("Facebook", "Instagram", "YouTube", "X", "Bluesky", "Mastodon",
          "Telegram", "Reddit", "LinkedIn", "Pinterest", "TikTok", "Threads",
          "WordPress", "E-mail", "Outro")

def campo(value, name, limit):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError("Campo inválido: " + name)
    return value.strip()

def criar_rascunho(*, campanha, intencao, canal, conta, horario, legenda,
                   root=None, manifest=None):
    """A intenção identifica uma publicação; nova revisão requer revisão explícita."""
    if canal not in CANAIS:
        raise ValueError("Canal não cadastrado")
    assets = []
    if manifest is not None:
        if root is None:
            raise ValueError("Pasta de mídias obrigatória")
        preflight(root, manifest)
        assets = manifest["assets"]
    draft = {"schema": "PublicationDraft/2", "estado": "rascunho", "aprovado": False,
             "editorial_version": "1", "campanha": campo(campanha, "campanha", 128),
             "intencao": campo(intencao, "intenção", 128), "canal": canal,
             "conta": campo(conta, "referência de conta", 128),
             "agendamento": utc(horario), "legenda": campo(legenda, "legenda", 20000),
             "midias": json.loads(canonical(assets)), "destino_proposto": "CMP"}
    draft["chave_idempotencia"] = hashlib.sha256(
        json.dumps(draft, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    return draft

def verificar_editorial(draft, root=None):
    if draft.get("editorial_version") != "1" or draft.get("destino_proposto") != "CMP":
        raise ValueError("Rascunho editorial incompatível")
    assets = draft.get("midias")
    if not isinstance(assets, list):
        raise ValueError("Manifesto inválido")
    rebuilt = criar_rascunho(campanha=draft.get("campanha"), intencao=draft.get("intencao"),
                            canal=draft.get("canal"), conta=draft.get("conta"),
                            horario=draft.get("agendamento"), legenda=draft.get("legenda"),
                            root=root, manifest={"schema":"MediaManifest/1","assets":assets} if assets else None)
    if canonical(rebuilt) != canonical(draft):
        raise ValueError("Rascunho divergente ou contém campos inesperados")
    return rebuilt

class Editorial(Fila):
    def __init__(self, path):
        super().__init__(path)
        with closing(self.connect()) as c, c:
            c.executescript("""
                CREATE TABLE IF NOT EXISTS editorial_intents(
                    intent TEXT PRIMARY KEY, job_id TEXT NOT NULL UNIQUE);
                CREATE TABLE IF NOT EXISTS editorial_revisions(job_id TEXT PRIMARY KEY, previous_id TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS editorial_events(
                    seq INTEGER PRIMARY KEY, job_id TEXT NOT NULL,
                    state TEXT NOT NULL, at TEXT NOT NULL);
            """)
    @staticmethod
    def _event(c, ident, state):
        c.execute("INSERT INTO editorial_events(job_id,state,at) VALUES(?,?,?)",
                  (ident, state, datetime.now(timezone.utc).isoformat()))
    def registrar(self, draft, root=None):
        draft = verificar_editorial(draft, root)
        ident = digest(draft)
        intent = digest([draft[k] for k in ("campanha", "intencao", "canal", "conta")])
        with closing(self.connect()) as c, c:
            c.execute("BEGIN IMMEDIATE")
            old = c.execute("SELECT job_id FROM editorial_intents WHERE intent=?", (intent,)).fetchone()
            if old:
                if old[0] != ident:
                    raise ValueError("Intenção existente com outra revisão; não substituir silenciosamente")
                return ident
            c.execute("INSERT OR IGNORE INTO jobs VALUES(?,?,?,'draft',NULL,NULL)",
                      (ident, canonical(draft), draft["agendamento"]))
            c.execute("INSERT INTO editorial_intents VALUES(?,?)", (intent, ident))
            self._event(c, ident, "draft")
        return ident
    def _editorial_row(self, c, ident):
        row = c.execute("SELECT j.* FROM jobs j JOIN editorial_intents i ON j.id=i.job_id WHERE j.id=?", (ident,)).fetchone()
        if row is None:
            raise ValueError("Tarefa editorial inexistente")
        return row
    def enviar_revisao(self, ident):
        with closing(self.connect()) as c, c:
            c.execute("BEGIN IMMEDIATE")
            row = self._editorial_row(c, ident)
            if row["state"] != "draft":
                raise ValueError("Somente rascunho pode entrar em revisão")
            c.execute("UPDATE jobs SET state='review' WHERE id=?", (ident,))
            self._event(c, ident, "review")
    def agendar_editorial(self, ident):
        with closing(self.connect()) as c, c:
            c.execute("BEGIN IMMEDIATE")
            row = self._editorial_row(c, ident)
            if row["state"] != "approved" or row["approved_hash"] != ident:
                raise ValueError("Aprovação da revisão exigida")
            c.execute("UPDATE jobs SET state='scheduled' WHERE id=?", (ident,))
            self._event(c, ident, "scheduled")
    def reagendar(self, ident, horario, *, root=None):
        """Cria revisão; invalida aprovação e preserva a anterior no histórico."""
        with closing(self.connect()) as c, c:
            c.execute("BEGIN IMMEDIATE")
            row = self._editorial_row(c, ident)
            if row["state"] not in ("draft", "review", "approved", "scheduled"):
                raise ValueError("Estado não permite reagendamento")
            draft = verificar_editorial(json.loads(row["payload"]), root)
            new_due = utc(horario)
            if new_due == row["due"]:
                return ident
            updated = dict(draft)
            updated["agendamento"] = new_due
            updated.pop("chave_idempotencia")
            updated["chave_idempotencia"] = hashlib.sha256(json.dumps(updated,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
            new_id = digest(updated)
            if c.execute("SELECT 1 FROM jobs WHERE id=?", (new_id,)).fetchone():
                raise ValueError("Revisão anterior já existe; escolha outro horário")
            c.execute("INSERT INTO jobs VALUES(?,?,?,'draft',NULL,NULL)", (new_id,canonical(updated),new_due))
            c.execute("UPDATE jobs SET state='superseded',approved_hash=NULL WHERE id=?", (ident,))
            c.execute("UPDATE editorial_intents SET job_id=? WHERE job_id=?", (new_id,ident))
            c.execute("INSERT INTO editorial_revisions VALUES(?,?)", (new_id,ident))
            self._event(c,ident,"superseded")
            self._event(c,new_id,"draft")
        return new_id
    def linhagem(self, ident):
        with closing(self.connect()) as c:
            rows = []
            seen = set()
            while ident and ident not in seen:
                seen.add(ident)
                rows.append({"id":ident,"events":[dict(r) for r in c.execute("SELECT state,at FROM editorial_events WHERE job_id=? ORDER BY seq",(ident,))]})
                p = c.execute("SELECT previous_id FROM editorial_revisions WHERE job_id=?", (ident,)).fetchone()
                ident = p[0] if p else None
            return rows
    def aprovar_editorial(self, ident, revision, *, root=None):
        if revision != ident:
            raise ValueError("Hash de aprovação divergente")
        with closing(self.connect()) as c, c:
            c.execute("BEGIN IMMEDIATE")
            row = self._editorial_row(c, ident)
            draft = verificar_editorial(json.loads(row["payload"]), root)
            if digest(draft) != ident or row["state"] != "review":
                raise ValueError("Envie à revisão antes de aprovar")
            c.execute("UPDATE jobs SET state='approved',approved_hash=? WHERE id=?", (ident, ident))
            self._event(c, ident, "approved")
    def cancelar_editorial(self, ident):
        with closing(self.connect()) as c, c:
            c.execute("BEGIN IMMEDIATE")
            row = self._editorial_row(c, ident)
            if row["state"] not in ("draft", "review", "approved", "scheduled"):
                raise ValueError("Somente tarefa não entregue pode ser cancelada")
            c.execute("UPDATE jobs SET state='cancelled',approved_hash=NULL WHERE id=?", (ident,))
            self._event(c, ident, "cancelled")
    def agenda(self, inicio, fim, canal=None):
        start, end = utc(inicio), utc(fim)
        if start >= end:
            raise ValueError("Intervalo inválido")
        with closing(self.connect()) as c:
            rows = c.execute("""SELECT j.* FROM jobs j JOIN editorial_intents i ON j.id=i.job_id
                                WHERE due>=? AND due<? ORDER BY due,id""", (start, end))
            out = []
            for row in rows:
                draft = json.loads(row["payload"])
                if canal is None or draft["canal"] == canal:
                    out.append({"id": row["id"], "due": row["due"], "state": row["state"], "draft": draft})
            return out
    def historico(self, ident):
        with closing(self.connect()) as c:
            return [dict(r) for r in c.execute("SELECT state,at FROM editorial_events WHERE job_id=? ORDER BY seq", (ident,))]
    def exportar_assistido(self, ident, destino, *, root=None):
        """ZIP local, sem envio. Falha ou arquivo existente nunca dispara nova tentativa."""
        destino = Path(destino)
        if destino.suffix.lower() != ".zip":
            raise ValueError("Destino deve terminar em .zip")
        with closing(self.connect()) as c, c:
            c.execute("BEGIN IMMEDIATE")
            row = self._editorial_row(c, ident)
            if row["state"] != "scheduled" or row["approved_hash"] != ident:
                raise ValueError("Requer revisão aprovada e agendada ainda não exportada")
            draft = verificar_editorial(json.loads(row["payload"]), root)
            if digest(draft) != ident:
                raise ValueError("Hash da revisão divergente")
            envelope = {"schema":"PublicationHandoff/1", "job_id":ident, "approved_hash":ident,
                        "draft":draft, "estado":"exportado_local", "publicado":False,
                        "aviso":"Contrato experimental; CMP não conectado. Não comprova entrega."}
            # Arquivo temporário na mesma pasta, publicado por hard link exclusivo.
            # Se a criação do link falhar, o estado permanece aprovado.
            tmp = None
            try:
                with tempfile.NamedTemporaryFile(dir=destino.parent, prefix=".publicador-", suffix=".tmp", delete=False) as f:
                    tmp = Path(f.name)
                with zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_STORED) as z:
                    z.writestr("manifesto.json", canonical(envelope))
                    for item in draft["midias"]:
                        path = _path(Path(root).resolve(strict=True), item["path"])
                        h = hashlib.sha256()
                        n = 0
                        with path.open("rb") as source, z.open("midias/" + item["path"], "w") as target:
                            while chunk := source.read(1024 * 1024):
                                n += len(chunk)
                                if n > item["bytes"]:
                                    raise ValueError("Mídia cresceu")
                                h.update(chunk)
                                target.write(chunk)
                        if n != item["bytes"] or h.hexdigest() != item["sha256"]:
                            raise ValueError("Mídia alterada na exportação")
                os.link(tmp, destino)
                c.execute("UPDATE jobs SET state='exported_local',receipt=? WHERE id=?",
                          (canonical({"estado":"exportado_local","publicado":False}), ident))
                self._event(c, ident, "exported_local")
            finally:
                if tmp is not None:
                    tmp.unlink(missing_ok=True)
        return envelope
