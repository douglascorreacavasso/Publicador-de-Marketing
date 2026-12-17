from contextlib import closing
import json, sqlite3, os
from pathlib import Path
from datetime import datetime, timezone
from .motor import processar
from .experiencia import rede_local, argumentos, comando_rede, pasta_dados
from .fila import Fila
NAMESPACE="publicador-marketing"
SERVICO="prevalidar_distribuicao"
NOME="Publicador de Marketing"
ID="Marketron.publicador-marketing"
COR="#34D399"
EXEMPLO='{"campanha":"camp-1","revisao":"rev-1","destino":"Instagram","aprovado":true}'

def registrar(banco, entrada, resultado):
    banco=Path(banco)
    banco.parent.mkdir(parents=True,exist_ok=True)
    with closing(sqlite3.connect(banco)) as con, con:
        con.execute("CREATE TABLE IF NOT EXISTS execucoes(id INTEGER PRIMARY KEY, criado_em TEXT, entrada TEXT, resultado TEXT)")
        con.execute("INSERT INTO execucoes(criado_em,entrada,resultado) VALUES (?,?,?)",(datetime.now(timezone.utc).isoformat(),entrada,json.dumps(resultado,ensure_ascii=False)))

def main():
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("--autoteste",action="store_true")
    p.add_argument("--entrada",type=Path)
    argumentos(p)
    p.add_argument('--enfileirar',type=Path)
    p.add_argument('--listar-fila',action='store_true')
    p.add_argument('--cancelar-job')
    p.add_argument('--exportar-job',nargs=2,metavar=('JOB','DESTINO'))
    a=p.parse_args()
    if a.autoteste:
        print(json.dumps(processar(EXEMPLO),ensure_ascii=False));return
    if comando_rede(a,NAMESPACE):return
    if any((a.enfileirar,a.listar_fila,a.cancelar_job,a.exportar_job)):
        if sum(bool(x) for x in (a.enfileirar,a.listar_fila,a.cancelar_job,a.exportar_job))!=1:p.error('Escolha uma operação de fila.')
        fila=Fila(pasta_dados(NAMESPACE)/'fila.sqlite')
        if a.enfileirar:
            pedido=json.loads(a.enfileirar.read_text(encoding='utf-8'));r=fila.enfileirar(pedido);entrada=pedido;servico='enfileirar'
        elif a.cancelar_job:r=fila.cancelar(a.cancelar_job);entrada={'job':a.cancelar_job};servico='cancelar_job'
        elif a.exportar_job:r=fila.exportar(*a.exportar_job);entrada={'job':a.exportar_job[0]};servico='exportar_job'
        else:print(json.dumps(fila.listar(),ensure_ascii=False));return
        try:r['experiencia_id']=rede_local(NAMESPACE).observar(servico,entrada,r,origem='externa')
        except Exception:r['aviso_experiencia']='Operação local realizada; memória indisponível.'
        print(json.dumps(r,ensure_ascii=False));return
    if a.entrada:
        r,eid=rede_local(NAMESPACE).executar(SERVICO,processar,a.entrada.read_text(encoding="utf-8"),"externa",a.chamada_id)
        print(json.dumps({**r,"experiencia_id":eid},ensure_ascii=False));return
    import tkinter as tk
    from tkinter import ttk,messagebox
    if os.name=="nt":
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(ID)
    root=tk.Tk();root.title(NOME+" — 0.2.0");root.geometry("950x730");root.minsize(680,540);root.configure(bg="#0A1428")
    base=Path(__file__).resolve().parent.parent/"identidade_visual"
    logo=tk.PhotoImage(file=str(base/"logo.png"));root.iconphoto(True,logo)
    if os.name=="nt":root.iconbitmap(str(base/"app.ico"))
    tk.Label(root,text=NOME,font=("Segoe UI",22,"bold"),bg="#0A1428",fg=COR).pack(pady=18)
    tk.Label(root,text="JSON: campanha, revisao, destino, aprovado. Apenas pré-validação local.",bg="#0A1428",fg="white").pack()
    entrada=tk.Text(root,height=8,bg="#162740",fg="white",insertbackground="white",wrap="word");entrada.pack(fill="x",padx=22,pady=10)
    barra=ttk.Frame(root);barra.pack(fill="x",padx=22)
    modo=tk.BooleanVar(value=True)
    saida=tk.Text(root,bg="#162740",fg="white",state="disabled",wrap="word")
    def exemplo():
        modo.set(True);entrada.delete("1.0","end");entrada.insert("1.0",EXEMPLO)
    def executar():
        try:
            e=entrada.get("1.0","end-1c")
            if modo.get():r=processar(e)
            else:
                r,eid=rede_local(NAMESPACE).executar(SERVICO,processar,e)
                r={**r,"experiencia_id":eid}
                registrar(Path(os.environ.get("LOCALAPPDATA",str(Path.home()/".local/share")))/ID/"dados.sqlite",e,r)
            saida.configure(state="normal");saida.delete("1.0","end");saida.insert("1.0",json.dumps(r,ensure_ascii=False,indent=2));saida.configure(state="disabled")
        except Exception as e:messagebox.showerror("Entrada inválida",str(e))
    ttk.Button(barra,text="Exemplo — Modo Aula",command=exemplo).pack(side="left")
    ttk.Button(barra,text="Validar intenção de distribuição",command=executar).pack(side="left",padx=8)
    ttk.Checkbutton(barra,text="Modo Aula (sem histórico)",variable=modo).pack(side="left")
    saida.pack(fill="both",expand=True,padx=22,pady=14);exemplo();root.mainloop()
if __name__=="__main__":main()
