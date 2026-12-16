import json
import hashlib

def processar(texto):
    d=json.loads(texto)
    if not isinstance(d,dict):
        raise ValueError("Informe um objeto JSON.")
    campos={}
    for k in ("campanha","revisao","destino"):
        v=d.get(k)
        if not isinstance(v,str) or not v.strip() or len(v)>160:
            raise ValueError("Campo obrigatório: "+k)
        campos[k]=v.strip()
    if d.get("aprovado") is not True:
        raise ValueError("Aprovação explícita exigida.")
    chave=hashlib.sha256(json.dumps(campos,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    return {"intencao":campos,"chave_preliminar":chave,"estado":"pre_validado",
            "limite":"Não verifica mídia, aprovação criptográfica ou envia publicação; contrato completo pendente."}
