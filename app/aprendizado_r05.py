"""Memória contextual opt-in, com o grafo local do especialista."""
import re

class MemoriaR05:
    def __init__(self, rede, opt_in=False):
        self.rede=rede
        self.opt_in=opt_in is True

    def observar(self, contexto, acao, id_sintetico, nota):
        if not self.opt_in:return False
        if contexto not in CONTEXTOS or acao not in ACOES or type(nota) is not int or nota not in (-1,1):
            raise ValueError("Contexto, ação ou nota de laboratório inválida")
        if not isinstance(id_sintetico,str) or not re.fullmatch(r"sint-[a-z0-9-]{3,42}",id_sintetico):
            raise ValueError("Use um identificador sintético sem conteúdo privado")
        servico=PREFIX+contexto+"."+acao
        eid=self.rede.observar(servico,{"caso":id_sintetico},{"nota_sintetica":nota},
                chamada_id=PREFIX+contexto+"."+acao+"."+id_sintetico)
        return self.rede.avaliar(eid,nota)

    def pesos(self, contexto):
        if not self.opt_in or contexto not in CONTEXTOS:return {}
        try:
            r=self.rede.resumo()
            return {e["servico"].split(".")[-1]:(e["suporte"]*e["peso"])/(e["suporte"]+4)
                    for e in r["feedbacks"] if e["servico"].startswith(PREFIX+contexto+".") and e["suporte"]>=4}
        except (OSError,RuntimeError):
            return {}
PREFIX="lab-r05-publicador."
CONTEXTOS=("cartao","boletim","legenda")
ACOES=("titulo","espacos","pontuacao")
from .fila import validar

def preflight(pedido,perfil,memoria):
    """Validação real continua soberana; candidato só reordena alertas verdadeiros."""
    job=validar(pedido)
    titulo,texto=job["titulo"],job["texto"]
    def alertas():
        if len(titulo)>55:yield ("titulo","Título acima de 55 caracteres na régua editorial experimental.")
        if any(x in texto for x in ("  ","\t","\n\n\n")):yield ("espacos","Espaçamento incomum no corpo.")
        if not texto.endswith((".","!","?")):yield ("pontuacao","Corpo sem pontuação final.")
    itens=list(alertas())
    baseline=list(itens)
    # Baseline técnico determinístico: prioriza o que mais afeta o formato.
    preferencias={"cartao":("titulo","espacos","pontuacao"),"boletim":("espacos","titulo","pontuacao"),"legenda":("pontuacao","espacos","titulo")}
    ordem=preferencias.get(perfil,ACOES)
    baseline.sort(key=lambda it:ordem.index(it[0]))
    pesos=memoria.pesos(perfil)
    mover=len(itens)>1 and all(x[0] in pesos for x in itens)
    scores=sorted(itens,key=lambda it:(-pesos.get(it[0],0),ordem.index(it[0])))
    if mover:
        mover=pesos[scores[0][0]]-pesos[scores[1][0]]>=.15 and scores!=baseline
    return {"estado":"apenas_preflight","alertas":scores if mover else baseline,
            "baseline":baseline,"absteve":not mover,"aprovacao":"não alterada"}
