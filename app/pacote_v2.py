"""Prepara pacote local rascunho de CreativePack/2; não publica."""
import argparse, hashlib, json
from pathlib import Path
from datetime import datetime
from urllib.parse import urlsplit

def preparar(manifesto, canal, conta, agendamento):
    manifesto=Path(manifesto); base=manifesto.parent.resolve()
    x=json.loads(manifesto.read_text(encoding="utf-8"))
    if x.get("schema")!="CreativePack/2": raise ValueError("Contrato não reconhecido")
    if not canal.strip() or not conta.strip(): raise ValueError("Canal e conta obrigatórios")
    dt=datetime.fromisoformat(agendamento)
    if dt.utcoffset() is None: raise ValueError("Agendamento exige fuso horário")
    link=urlsplit(x["link"])
    if link.scheme not in ("http","https") or not link.hostname: raise ValueError("Link inválido")
    midias=[]
    for m in x["midias"]:
        arq=(base/m["arquivo"]).resolve()
        if not arq.is_relative_to(base) or not arq.is_file(): raise ValueError("Arquivo ausente ou fora do pacote")
        with arq.open("rb") as f:
            h=hashlib.sha256()
            for bloco in iter(lambda:f.read(1024*1024),b""): h.update(bloco)
        if h.hexdigest()!=m["sha256"]: raise ValueError("Mídia alterada")
        midias.append({"arquivo":str(arq.relative_to(base)),"sha256":h.hexdigest(),"bytes":arq.stat().st_size})
    if not midias: raise ValueError("Sem mídias")
    pacote={"schema":"PublicationDraft/2","canal":canal,"conta":conta,"agendamento":dt.isoformat(),"legenda":x["legenda"],"tags":x["tags"],"link":x["link"],"midias":midias,"criativo_sha256":hashlib.sha256(manifesto.read_bytes()).hexdigest(),"estado":"rascunho","destino_proposto":"CMP","aprovado":False}
    pacote["chave_idempotencia"]=hashlib.sha256(json.dumps(pacote,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    return pacote

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("manifesto");p.add_argument("canal");p.add_argument("conta");p.add_argument("agendamento");p.add_argument("saida",type=Path)
    a=p.parse_args(); r=preparar(a.manifesto,a.canal,a.conta,a.agendamento)
    with a.saida.open("x",encoding="utf-8") as f: json.dump(r,f,ensure_ascii=False,indent=2)
if __name__=="__main__": main()
