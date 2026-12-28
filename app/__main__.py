from contextlib import closing
import json, sqlite3, os
from pathlib import Path
from datetime import datetime, timezone
from .motor import processar
from .experiencia import rede_local, argumentos, comando_rede, pasta_dados
from .fila import Fila, validar
from .arquivos import ler_entrada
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
    p.add_argument("--estudio",action="store_true",help="Abrir estúdio editorial experimental local")
    p.add_argument("--entrada",type=Path)
    argumentos(p)
    p.add_argument('--enfileirar',type=Path)
    p.add_argument('--listar-fila',action='store_true')
    p.add_argument('--cancelar-job')
    p.add_argument('--exportar-job',nargs=2,metavar=('JOB','DESTINO'))
    p.add_argument("--preflight-legenda",type=Path,help="Pré-flight local de legenda; sem fila ou conta")
    p.add_argument("--limite-editorial",type=int)
    p.add_argument("--cain-feedback",nargs=2,metavar=("RECIBO","NOTA"))
    a=p.parse_args()
    if a.preflight_legenda:
        if any((a.autoteste,a.estudio,a.entrada,a.enfileirar,a.listar_fila,a.cancelar_job,a.exportar_job,a.cain_feedback,a.exportar_experiencias,a.resumo_rede,a.avaliar)):p.error("Escolha somente o pre-flight local.")
        if a.limite_editorial is None:p.error("Informe --limite-editorial.")
        from .cain_preflight import preflight
        print(json.dumps(preflight(ler_entrada(a.preflight_legenda),a.limite_editorial),ensure_ascii=False));return
    if a.cain_feedback:
        if any((a.autoteste,a.estudio,a.entrada,a.enfileirar,a.listar_fila,a.cancelar_job,a.exportar_job,a.exportar_experiencias,a.resumo_rede,a.avaliar)):p.error("Escolha somente feedback CAIN.")
        from .cain_preflight import feedback
        receipt,nota=a.cain_feedback
        if nota not in ("1","-1"):p.error("Nota CAIN: 1 ou -1")
        print(json.dumps(feedback(receipt,nota=="1")));return
    if a.estudio:
        if any((a.autoteste,a.entrada,a.enfileirar,a.listar_fila,a.cancelar_job,a.exportar_job,a.exportar_experiencias,a.resumo_rede,a.avaliar)):p.error("Escolha apenas o estúdio ou outra operação.")
        from .estudio_editorial import main as estudio
        estudio();return
    if a.autoteste:
        print(json.dumps(processar(EXEMPLO),ensure_ascii=False));return
    if comando_rede(a,NAMESPACE):return
    if any((a.enfileirar,a.listar_fila,a.cancelar_job,a.exportar_job)):
        if sum(bool(x) for x in (a.enfileirar,a.listar_fila,a.cancelar_job,a.exportar_job))!=1:p.error('Escolha uma operação de fila.')
        fila=Fila(pasta_dados(NAMESPACE)/'fila.sqlite')
        if a.enfileirar:
            pedido=json.loads(ler_entrada(a.enfileirar));r=fila.enfileirar(pedido);entrada=pedido;servico='enfileirar'
        elif a.cancelar_job:r=fila.cancelar(a.cancelar_job);entrada={'job':a.cancelar_job};servico='cancelar_job'
        elif a.exportar_job:r=fila.exportar(*a.exportar_job);entrada={'job':a.exportar_job[0]};servico='exportar_job'
        else:print(json.dumps(fila.listar(),ensure_ascii=False));return
        try:r['experiencia_id']=rede_local(NAMESPACE).observar(servico,entrada,r,origem='externa')
        except Exception:r['aviso_experiencia']='Operação local realizada; memória indisponível.'
        print(json.dumps(r,ensure_ascii=False));return
    if a.entrada:
        r,eid=rede_local(NAMESPACE).executar(SERVICO,processar,ler_entrada(a.entrada),"externa",a.chamada_id)
        print(json.dumps({**r,"experiencia_id":eid},ensure_ascii=False));return
    import tkinter as tk
    from tkinter import ttk,messagebox,filedialog
    if os.name=="nt":
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(ID)
    root=tk.Tk();root.title(NOME+" — 0.4.0");root.geometry("950x730");root.minsize(680,600);root.configure(bg="#0A1428")
    from .tema import instalar
    instalar(root,COR)
    base=Path(__file__).resolve().parent.parent/"identidade_visual"
    logo=tk.PhotoImage(file=str(base/"logo.png"));root.iconphoto(True,logo)
    if os.name=="nt":root.iconbitmap(str(base/"app.ico"))
    tk.Label(root,text=NOME,font=("Segoe UI",22,"bold"),bg="#0A1428",fg=COR).pack(pady=18)
    tk.Label(root,text="JSON: campanha, revisao, destino, aprovado. Apenas pré-validação local.",bg="#0A1428",fg="white").pack()
    ttk.Label(root,text="01  ·  Dados de entrada",style="Section.TLabel").pack(anchor="w",padx=22,pady=(8,0))
    entrada=tk.Text(root,height=7,bg="#162740",fg="white",insertbackground="white",wrap="word");entrada.pack(fill="x",padx=22,pady=10)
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
    ttk.Button(barra,text="Exemplo — Modo Aula",command=exemplo).grid(row=0,column=0,sticky="w")
    ttk.Button(barra,text="Validar intenção de distribuição",command=executar,style="Accent.TButton").grid(row=0,column=1,sticky="w",padx=8)
    ttk.Checkbutton(barra,text="Modo Aula — sem gravação de experiência",variable=modo).grid(row=1,column=0,columnspan=2,sticky="w",pady=(4,0))
    def abrir_fila():
        if modo.get():
            messagebox.showinfo("Modo Aula","Desmarque Modo Aula para acessar a fila real. Nenhuma tarefa de aula será agendada.")
            return
        try:fila=Fila(pasta_dados(NAMESPACE)/"fila.sqlite")
        except Exception as exc:messagebox.showerror("Fila",str(exc));return
        w=tk.Toplevel(root);w.title("Fila local de distribuição");w.geometry("1000x650");w.minsize(760,500)
        # Janela modal evita alterações de modo enquanto a fila está aberta.
        w.transient(root);w.grab_set()
        ttk.Label(w,text="Distribuição assistida — nenhum envio remoto",font=("Segoe UI",15,"bold")).pack(pady=12)
        tabela=ttk.Treeview(w,columns=("campanha","destino","horario","estado"),show="headings",selectmode="browse")
        for col,label,width in [("campanha","Campanha",190),("destino","Destino",130),("horario","Agendado (UTC)",210),("estado","Estado",160)]:
            tabela.heading(col,text=label);tabela.column(col,width=width)
        tabela.pack(fill="both",expand=True,padx=12,pady=8)
        detalhe=tk.Text(w,height=8,wrap="word",state="disabled");detalhe.pack(fill="x",padx=12,pady=8)
        itens={}
        def mostrar(texto):
            detalhe.configure(state="normal");detalhe.delete("1.0","end");detalhe.insert("1.0",texto);detalhe.configure(state="disabled")
        def selecao():
            ids=tabela.selection()
            if not ids:raise ValueError("Selecione um job.")
            return ids[0]
        def detalhe_selecao(_=None):
            try:
                j=itens[selecao()]
                mostrar(json.dumps(j,ensure_ascii=False,indent=2))
            except ValueError:mostrar("")
        def atualizar():
            tabela.delete(*tabela.get_children());itens.clear()
            for item in fila.listar():
                j=item["job"];id=j["job_id"];itens[id]=item
                tabela.insert("","end",iid=id,values=(j["campanha"],j["destino"],j["agendado_em"],item["estado"]))
            mostrar("Selecione um job. A lista mostra até 1000 registros recentes.")
        def observar(servico,entrada,r):
            try:rede_local(NAMESPACE).observar(servico,entrada,r,origem="local")
            except Exception:messagebox.showwarning("Memória","Operação local realizada; registro de experiência indisponível.",parent=w)
        def importar_job():
            path=filedialog.askopenfilename(parent=w,title="Importar pedido aprovado pelo Marketron",filetypes=[("JSON","*.json")])
            if not path:return
            try:
                pedido=json.loads(ler_entrada(path));j=validar(pedido)
                msg=f"Campanha: {j['campanha']}\nDestino: {j['destino']}\nConta: {j['conta_ref']}\nHorário UTC: {j['agendado_em']}\n\n{j['titulo']}\n{j['texto']}\n\nConfirmar inclusão na fila local?"
                if not messagebox.askyesno("Revisar pedido",msg,parent=w):return
                r=fila.enfileirar(pedido);observar("enfileirar",pedido,r);atualizar()
                messagebox.showinfo("Fila","Pedido novo." if r["novo"] else "Intenção existente; nenhuma duplicação.",parent=w)
            except Exception as exc:messagebox.showerror("Importação",str(exc),parent=w)
        def cancelar():
            try:
                id=selecao()
                if messagebox.askyesno("Cancelar job","Cancelar tarefa local ainda não exportada?",parent=w):
                    r=fila.cancelar(id);observar("cancelar_job",{"job":id},r);atualizar()
            except Exception as exc:messagebox.showerror("Cancelamento",str(exc),parent=w)
        def exportar():
            try:
                id=selecao()
                path=filedialog.asksaveasfilename(parent=w,initialfile="pedido-distribuicao.json",defaultextension=".json",filetypes=[("JSON","*.json")])
                if path:
                    r=fila.exportar(id,path);observar("exportar_job",{"job":id},r);atualizar()
                    messagebox.showinfo("Exportação","Arquivo salvo para entrega assistida; não foi publicado.",parent=w)
            except Exception as exc:messagebox.showerror("Exportação",str(exc),parent=w)
        b=ttk.Frame(w);b.pack(fill="x",padx=12,pady=12)
        for label,cmd in [("Importar pedido",importar_job),("Atualizar",atualizar),("Cancelar job",cancelar),("Exportar job",exportar),("Fechar",w.destroy)]:
            ttk.Button(b,text=label,command=cmd).pack(side="left",padx=4)
        tabela.bind("<<TreeviewSelect>>",detalhe_selecao)
        atualizar()
    fila_barra=ttk.Frame(root);fila_barra.pack(fill="x",padx=22,pady=8)
    ttk.Button(fila_barra,text="Abrir fila real de distribuição",command=abrir_fila).pack(side="left")
    ttk.Label(root,text="02  ·  Resultado da operação",style="Section.TLabel").pack(anchor="w",padx=22,pady=(4,0))
    saida.pack(fill="both",expand=True,padx=22,pady=14);exemplo();root.mainloop()
if __name__=="__main__":main()
