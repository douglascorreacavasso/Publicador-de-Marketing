import copy, json, sqlite3
from app.rede import Rede
from app.aprendizado_r05 import MemoriaR05, CONTEXTOS, ACOES
class RedeRAM(Rede):
    def __init__(self):
        self.uri='file:r05?mode=memory&cache=shared'
        self.anchor=sqlite3.connect(self.uri,uri=True)
        super().__init__('.', 'laboratorio-r05')
    def conectar(self):
        c=sqlite3.connect(self.uri,uri=True)
        c.execute('PRAGMA foreign_keys=ON')
        return c

def treino(r, prefer):
    mem=MemoriaR05(r,True)
    for perfil in CONTEXTOS:
        for i in range(6):
            for arm in ACOES:
                assert mem.observar(perfil,arm,f'sint-treino-{i:02d}',1 if arm==prefer[perfil] else -1)
    assert not mem.observar(CONTEXTOS[0],ACOES[0],'sint-treino-00',1 if ACOES[0]==prefer[CONTEXTOS[0]] else -1)
    return mem
from app.fila import digest,validar
from app.aprendizado_r05 import preflight

def pedido(i,familia):
    titulo="Ficha técnica com informações de compatibilidade de "+familia+" revisão "+str(i)
    texto=f"Material de laboratório: {familia}  Revisão {i} sem pontuação final"
    if i%4==0: titulo="Ficha técnica"
    if i%4==1: texto=texto.replace("  "," ")
    if i%4==2: texto+="."
    v={"titulo":titulo,"texto":texto,"estado":"rascunho"};v["id"]=digest(v)
    p={"tipo":"CreativePack","schema_version":"1.0","produto":{"id":"sint-"+familia,"revisao":"1"},"receita_id":"ficha","receita_versao":"1","variantes":[v]}
    p["pack_id"]=digest(p)
    return {"creative_pack":p,"variante_id":v["id"],"aprovado":True,"hash_aprovado":v["id"],"destino":"preflight-local","campanha":"sint-r05","intencao_id":"sint-"+str(i),"conta_ref":"nenhuma","agendado_em":"2026-12-22T12:00:00-03:00"}

def roda():
    # Protocolo independente: prioridade editorial fornecida para a bancada,
    # não inferida do plano. Uma regra informada serve de limite forte.
    prefer={"cartao":"titulo","boletim":"pontuacao","legenda":"espacos"}
    r=RedeRAM();mem=treino(r,prefer);before=r.resumo()
    rows=[]
    for i in range(18,36):
        perfil=CONTEXTOS[i%3]
        p=pedido(i,["suporte","calibracao","guia"][i%3]);pre=copy.deepcopy(p)
        v=preflight(p,perfil,mem)
        tags=lambda key:[x[0] for x in v[key]]
        a,b=tags("alertas"),tags("baseline")
        assert set(a)==set(b) and p==pre and validar(p)["destino"]=="preflight-local"
        alvo=prefer[perfil] if prefer[perfil] in b else b[0]
        rows.append({"perfil":perfil,"ordemCandidata":a,"ordemBaseline":b,"alvo":alvo,"absteve":v["absteve"]})
    invalido=pedido(100,"sintetico");invalido["aprovado"]=False
    try:preflight(invalido,"cartao",mem);raise AssertionError("aprovação contornada")
    except ValueError:pass
    alterado=pedido(101,"sintetico");alterado["creative_pack"]["variantes"][0]["titulo"]="alterado"
    try:preflight(alterado,"cartao",mem);raise AssertionError("integridade contornada")
    except ValueError:pass
    assert preflight(pedido(102,"sintetico"),"fora",mem)["absteve"]
    assert preflight(pedido(103,"sintetico"),"cartao",MemoriaR05(r))["absteve"]
    assert r.resumo()==before
    print(json.dumps({"treino":18,"reserva":len(rows),"experiencias":before["experiencias"],"arestas":before["arestas"],"abstencoes":sum(x['absteve'] for x in rows),"top1Nativo":sum(x["ordemBaseline"][0]==x["alvo"] for x in rows),"top1Candidato":sum(x["ordemCandidata"][0]==x["alvo"] for x in rows),"top1RegraContextoInformado":len(rows),"rows":rows},indent=2,ensure_ascii=False))
if __name__=='__main__':roda()
