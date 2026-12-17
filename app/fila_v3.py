"""Outbox SQLite local: aprovação explícita, fila e entrega incerta.
Não envia publicações, não contém credenciais ou cliente remoto.
"""
import argparse,hashlib,json,sqlite3
from pathlib import Path
from datetime import datetime,timezone
from contextlib import closing

def canonical(x):
    return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False)
def digest(x):return hashlib.sha256(canonical(x).encode()).hexdigest()
def utc(s):
    dt=datetime.fromisoformat(s)
    if dt.utcoffset() is None:raise ValueError("Horário sem fuso")
    return dt.astimezone(timezone.utc).isoformat()

class Fila:
    def __init__(self,path):
        self.path=Path(path);self.path.parent.mkdir(parents=True,exist_ok=True)
        with closing(self.connect()) as c,c:
            c.execute("CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY, payload TEXT NOT NULL, due TEXT NOT NULL, state TEXT NOT NULL, approved_hash TEXT, receipt TEXT)")
    def connect(self):
        c=sqlite3.connect(self.path,timeout=10);c.row_factory=sqlite3.Row;return c
    def importar(self,draft):
        if draft.get("schema")!="PublicationDraft/2" or draft.get("aprovado") is not False or draft.get("estado")!="rascunho":raise ValueError("Somente rascunho V2")
        key=draft.get("chave_idempotencia");raw={k:v for k,v in draft.items() if k!="chave_idempotencia"}
        expected=hashlib.sha256(json.dumps(raw,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
        if key!=expected:raise ValueError("Chave divergente")
        due=utc(draft["agendamento"]);payload=canonical(draft);ident=digest(draft)
        with closing(self.connect()) as c,c:
            c.execute("INSERT OR IGNORE INTO jobs VALUES(?,?,?,'draft',NULL,NULL)",(ident,payload,due))
        return ident
    def obter(self,ident):
        with closing(self.connect()) as c:
            r=c.execute("SELECT * FROM jobs WHERE id=?",(ident,)).fetchone()
        if r is None:raise KeyError(ident)
        return dict(r)
    def aprovar(self,ident,hash_revisao):
        if ident!=hash_revisao:raise ValueError("Aprovação não corresponde à revisão")
        with closing(self.connect()) as c,c:
            if c.execute("UPDATE jobs SET state='approved',approved_hash=? WHERE id=? AND state='draft'",(hash_revisao,ident)).rowcount!=1:raise ValueError("Estado não permite aprovar")
    def cancelar(self,ident):
        with closing(self.connect()) as c,c:
            if c.execute("UPDATE jobs SET state='cancelled' WHERE id=? AND state IN ('draft','approved')",(ident,)).rowcount!=1:raise ValueError("Estado não permite cancelar")
    def reservar(self,agora):
        """Reserva para revisão de transporte, não executa envio. Não repete em timeout."""
        now=utc(agora)
        with closing(self.connect()) as c,c:
            c.execute("BEGIN IMMEDIATE")
            r=c.execute("SELECT * FROM jobs WHERE state='approved' AND approved_hash=id AND due<=? ORDER BY due,id LIMIT 1",(now,)).fetchone()
            if r is None:return None
            c.execute("UPDATE jobs SET state='reserved' WHERE id=?",(r["id"],))
            return {"id":r["id"],"payload":json.loads(r["payload"]),"estado":"reserved","destino":"CMP (não conectado)"}
    def incerto(self,ident):
        with closing(self.connect()) as c,c:
            if c.execute("UPDATE jobs SET state='uncertain' WHERE id=? AND state='reserved'",(ident,)).rowcount!=1:raise ValueError("Estado inválido")
    def listar(self):
        with closing(self.connect()) as c:return [dict(r) for r in c.execute("SELECT id,due,state,approved_hash FROM jobs ORDER BY due,id")]

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("db");s=p.add_subparsers(dest="acao",required=True)
    i=s.add_parser("importar");i.add_argument("manifesto",type=Path)
    a=s.add_parser("aprovar");a.add_argument("id");a.add_argument("hash_revisao")
    for n in ("cancelar","incerto"):
        k=s.add_parser(n);k.add_argument("id")
    s.add_parser("listar")
    x=p.parse_args();q=Fila(x.db)
    if x.acao=="importar":r=q.importar(json.loads(x.manifesto.read_text(encoding="utf-8")))
    elif x.acao=="listar":r=q.listar()
    elif x.acao=="aprovar":r=q.aprovar(x.id,x.hash_revisao)
    else:r=getattr(q,x.acao)(x.id)
    print(json.dumps(r,ensure_ascii=False))
if __name__=="__main__":main()
