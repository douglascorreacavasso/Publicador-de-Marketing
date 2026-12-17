"""Fila local de materiais textuais revisados. Não publica em plataforma."""
import hashlib
import json
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False).encode()).hexdigest()

def campo(d,k,n):
    v=d.get(k)
    if not isinstance(v,str) or not v.strip() or len(v)>n:
        raise ValueError("Campo inválido: "+k)
    return v.strip()

def validar(d):
    if not isinstance(d,dict):raise ValueError("Pedido inválido.")
    p=d.get("creative_pack")
    if not isinstance(p,dict) or p.get("tipo")!="CreativePack" or p.get("schema_version")!="1.0":
        raise ValueError("CreativePack V1 exigido.")
    if p.get("pack_id")!=digest({k:v for k,v in p.items() if k not in ("pack_id","experiencia_id")}):
        raise ValueError("Pacote alterado ou incompleto.")
    variantes=p.get("variantes")
    if not isinstance(variantes,list) or not 1<=len(variantes)<=20 or any(not isinstance(v,dict) for v in variantes):
        raise ValueError("Variantes inválidas.")
    vid=campo(d,"variante_id",128)
    sel=[v for v in variantes if v.get("id")==vid]
    if len(sel)!=1:raise ValueError("Selecione uma variante única.")
    v=sel[0]
    if v.get("id")!=digest({k:x for k,x in v.items() if k!="id"}):raise ValueError("Variante alterada.")
    if d.get("aprovado") is not True or d.get("hash_aprovado")!=vid:
        raise ValueError("Aprovação explícita desta revisão exigida.")
    titulo=campo(v,"titulo",300);texto=campo(v,"texto",2000)
    pdt=p.get("produto")
    if not isinstance(pdt,dict):raise ValueError("Produto inválido.")
    destino=campo(d,"destino",120)
    campanha=campo(d,"campanha",128)
    intencao=campo(d,"intencao_id",128)
    conta=campo(d,"conta_ref",128)
    horario=campo(d,"agendado_em",64)
    dt=datetime.fromisoformat(horario)
    if dt.utcoffset() is None:raise ValueError("Horário requer fuso explícito.")
    job={"tipo":"PublicationJob","schema_version":"1.0","campanha":campanha,"intencao_id":intencao,
         "conta_ref":conta,"destino":destino,"agendado_em":dt.astimezone(timezone.utc).isoformat(),
         "creative_pack_id":p["pack_id"],"variante_id":vid,"produto_id":campo(pdt,"id",128),
         "produto_revisao":campo(pdt,"revisao",128),"receita_id":campo(p,"receita_id",128),
         "receita_versao":campo(p,"receita_versao",128),"titulo":titulo,"texto":texto}
    job["job_id"]=digest([campanha,intencao,conta,destino])
    return job

class Fila:
    def __init__(self,path):
        self.path=Path(path);self.path.parent.mkdir(parents=True,exist_ok=True)
        with closing(self.conectar()) as c,c:
            c.executescript("""CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY,payload TEXT NOT NULL,status TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS eventos(id INTEGER PRIMARY KEY,job_id TEXT REFERENCES jobs(id),estado TEXT,criado_em TEXT);""")
    def conectar(self):
        c=sqlite3.connect(self.path,timeout=15);c.execute("PRAGMA foreign_keys=ON");return c
    def _evento(self,c,id,status):
        c.execute("INSERT INTO eventos(job_id,estado,criado_em) VALUES(?,?,?)",(id,status,datetime.now(timezone.utc).isoformat()))
    def enfileirar(self,pedido):
        j=validar(pedido);id=j["job_id"]
        raw=json.dumps(j,sort_keys=True,ensure_ascii=False)
        with closing(self.conectar()) as c,c:
            c.execute("BEGIN IMMEDIATE")
            row=c.execute("SELECT payload,status FROM jobs WHERE id=?",(id,)).fetchone()
            if row:
                if row[0]!=raw:raise ValueError("Intenção existente com outra revisão ou horário; crie nova intenção.")
                return {"job_id":id,"estado":row[1],"novo":False}
            c.execute("INSERT INTO jobs VALUES(?,?,'agendado_local')",(id,raw));self._evento(c,id,"agendado_local")
        return {"job_id":id,"estado":"agendado_local","novo":True}
    def listar(self):
        with closing(self.conectar()) as c:
            return [{"job":json.loads(p),"estado":s} for p,s in c.execute("SELECT payload,status FROM jobs ORDER BY rowid DESC LIMIT 1000")]
    def cancelar(self,id):
        with closing(self.conectar()) as c,c:
            c.execute("BEGIN IMMEDIATE")
            cur=c.execute("UPDATE jobs SET status='cancelado' WHERE id=? AND status='agendado_local'",(id,))
            if not cur.rowcount:raise ValueError("Só é possível cancelar job local não exportado.")
            self._evento(c,id,"cancelado")
        return {"job_id":id,"estado":"cancelado"}
    def exportar(self,id,dest):
        with closing(self.conectar()) as c,c:
            c.execute("BEGIN IMMEDIATE")
            row=c.execute("SELECT payload,status FROM jobs WHERE id=?",(id,)).fetchone()
            if not row or row[1] not in ("agendado_local","exportado_local"):raise ValueError("Job não exportável.")
            pacote={"job":json.loads(row[0]),"estado":"exportado_local","publicado":False,
                    "aviso":"Pacote para entrega assistida. Não comprova publicação."}
            with Path(dest).open("x",encoding="utf-8") as f:json.dump(pacote,f,ensure_ascii=False,indent=2)
            if row[1]!="exportado_local":
                c.execute("UPDATE jobs SET status='exportado_local' WHERE id=?",(id,));self._evento(c,id,"exportado_local")
        return {"job_id":id,"estado":"exportado_local","publicado":False}
