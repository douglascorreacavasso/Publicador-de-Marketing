# Janela do Windows • infraestrutura Codex, 27/12/2026
def janela_desktop(root):
    import sys
    if sys.platform == 'win32':
        root.after(60, lambda: _integrar_topo(root))
    return root


def _integrar_topo(root):
    import ctypes
    from ctypes import wintypes
    import tkinter as tk
    from tkinter import ttk
    name = ''
    head = root.nametowidget(name) if name else root
    u=ctypes.WinDLL('user32',use_last_error=True);g=ctypes.WinDLL('gdi32')
    u.GetAncestor.argtypes=[wintypes.HWND,wintypes.UINT];u.GetAncestor.restype=wintypes.HWND
    u.GetWindowLongW.argtypes=[wintypes.HWND,ctypes.c_int];u.GetWindowLongW.restype=ctypes.c_long
    u.SetWindowLongW.argtypes=[wintypes.HWND,ctypes.c_int,ctypes.c_long];u.SetWindowLongW.restype=ctypes.c_long
    u.SetWindowPos.argtypes=[wintypes.HWND,wintypes.HWND,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_int,wintypes.UINT]
    u.IsZoomed.argtypes=[wintypes.HWND];u.GetWindowRect.argtypes=[wintypes.HWND,ctypes.POINTER(wintypes.RECT)]
    u.ShowWindow.argtypes=[wintypes.HWND,ctypes.c_int]
    u.SendMessageW.argtypes=[wintypes.HWND,wintypes.UINT,wintypes.WPARAM,wintypes.LPARAM]
    u.SetWindowRgn.argtypes=[wintypes.HWND,wintypes.HANDLE,wintypes.BOOL]
    g.CreateRoundRectRgn.argtypes=[ctypes.c_int]*6;g.CreateRoundRectRgn.restype=wintypes.HANDLE
    g.DeleteObject.argtypes=[wintypes.HANDLE]
    g.CreateRectRgn.argtypes=[ctypes.c_int]*4;g.CreateRectRgn.restype=wintypes.HANDLE
    g.CombineRgn.argtypes=[wintypes.HANDLE,wintypes.HANDLE,wintypes.HANDLE,ctypes.c_int]
    def hwnd():return u.GetAncestor(root.winfo_id(),2)
    last_region=[None]
    def region(event=None):
        if event is not None and event.widget!=root:return
        h=hwnd()
        if not h:return
        a=wintypes.RECT();u.GetWindowRect(h,ctypes.byref(a));w=a.right-a.left;z=a.bottom-a.top
        zoomed=bool(u.IsZoomed(h));key=(h,w,z,zoomed)
        if key==last_region[0] or min(w,z)<30:return
        last_region[0]=key
        if zoomed:u.SetWindowRgn(h,None,True)
        else:
            reg=g.CreateRoundRectRgn(0,0,w+1,z+1,28,28)
            bottom=g.CreateRectRgn(0,22,w+1,z+1);g.CombineRgn(reg,reg,bottom,2);g.DeleteObject(bottom)
            if not u.SetWindowRgn(h,reg,True):g.DeleteObject(reg)
    def frame(event=None):
        if event is not None and event.widget!=root:return
        h=hwnd()
        if not h:return
        s=u.GetWindowLongW(h,-16)
        desired=s&~(0x00C00000|0x00040000) # sem título e sem borda; grip Tk mantém redimensionamento
        if s!=desired:
            u.SetWindowLongW(h,-16,desired)
            u.SetWindowPos(h,None,0,0,0,0,0x37)
        region()
    def toggle():
        h=hwnd()
        if h:u.ShowWindow(h,9 if u.IsZoomed(h) else 3)
    def minimise():
        h=hwnd()
        if h:u.ShowWindow(h,6)
    def close():
        # original WM_DELETE_WINDOW custom protocol (investigation stop/return) preserved.
        protocol=root.protocol('WM_DELETE_WINDOW')
        if protocol:root.tk.eval(protocol)
        else:root.destroy()
    def drag(e):
        h=hwnd()
        if h:u.ReleaseCapture();u.SendMessageW(h,0xA1,2,0)
        return 'break'
    bg = head.cget('background') if 'background' in head.keys() else ttk.Style().lookup('TFrame','background') or '#eeeeee'
    fg = '#f4f5fa' if sum(root.winfo_rgb(bg)) < 100000 else '#1f2732'
    ctrl = tk.Frame(head, bg=bg)
    if name:
        ctrl.pack(side='right',before=head.pack_slaves()[0],padx=(3,9))
    else:
        ctrl.place(relx=1,x=-9,y=8,anchor='ne')
    handle = tk.Label(ctrl,text='⠿',bg=bg,fg=fg,cursor='fleur',font=('Segoe UI Symbol',12))
    handle.pack(side='left',padx=3)
    for label,action in [('−',minimise),('□',toggle),('×',close)]:
        tk.Button(ctrl,text=label,command=action,takefocus=True,width=2,relief='flat',bd=0,
                  bg=bg,fg=fg,activebackground='#b33139' if label=='×' else '#506079',
                  activeforeground='white',font=('Segoe UI Symbol',12)).pack(side='left',padx=1)
    handle.bind('<ButtonPress-1>',drag)
    if name:
        head.bind('<ButtonPress-1>',drag,add='+')
        head.bind('<Double-Button-1>',lambda e:toggle(),add='+')
    root.bind('<Map>',frame,add='+');root.bind('<Configure>',region,add='+')
    root.after_idle(frame)
    # Native Tk sizegrip maintains resize without the Windows rim.
    grip=ttk.Sizegrip(root);grip.place(relx=1,rely=1,anchor='se',x=-2,y=-2)
    root._frame_controls=ctrl
    root._frame_grip=grip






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
    root=janela_desktop(tk.Tk());root.title(NOME+" — 0.4.0");root.geometry("950x730");root.minsize(680,600);root.configure(bg="#0A1428")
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
