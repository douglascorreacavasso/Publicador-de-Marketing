# Janela do Windows • infraestrutura Codex, 27/12/2026
"""Moldura Windows para a janela principal. Mantém cliente, eventos e menu do sistema."""
def janela_desktop(app):
    import sys
    if sys.platform != "win32":
        return app
    if hasattr(app, "winfo_id"):
        def attach():
            import ctypes as c
            root = c.windll.user32.GetAncestor(app.winfo_id(), 2)
            if root:
                _moldura_windows(root, app)
        app.bind("<Map>", lambda e: attach() if e.widget is app else None, add="+")
        app.after(60, attach)
    elif hasattr(app.events, "before_show"):
        def attach():
            if hasattr(app.native, "Handle"):
                _moldura_windows(int(app.native.Handle.ToInt64()), app)
        app.events.before_show += attach
    return app


def _moldura_windows(hwnd, owner):
    import ctypes as c
    from ctypes import wintypes as w
    import logging
    if getattr(owner, "_desktop_frame_hwnd", None) == hwnd:
        return
    u, g, cc = (c.WinDLL(x) for x in ("user32", "gdi32", "comctl32"))
    ptr, num, uint, rect = c.c_void_p, c.c_ssize_t, c.c_size_t, w.RECT
    callback = c.WINFUNCTYPE(num, ptr, w.UINT, uint, num, uint, uint)
    def api(lib, name, out, *types):
        fn = getattr(lib, name)
        fn.restype, fn.argtypes = out, types
        return fn
    forward = api(cc, "DefSubclassProc", num, ptr, w.UINT, uint, num)
    install = api(cc, "SetWindowSubclass", w.BOOL, ptr, callback, uint, uint)
    remove = api(cc, "RemoveWindowSubclass", w.BOOL, ptr, callback, uint)
    region = api(u, "SetWindowRgn", c.c_int, ptr, ptr, w.BOOL)
    rounded = api(g, "CreateRoundRectRgn", ptr, *([c.c_int] * 6))
    box = api(g, "CreateRectRgn", ptr, *([c.c_int] * 4))
    union = api(g, "CombineRgn", c.c_int, ptr, ptr, ptr, c.c_int)
    delete = api(g, "DeleteObject", w.BOOL, ptr)
    zoom = api(u, "IsZoomed", w.BOOL, ptr)
    iconic = api(u, "IsIconic", w.BOOL, ptr)
    bounds = api(u, "GetWindowRect", w.BOOL, ptr, c.POINTER(rect))
    dc_for = api(u, "GetWindowDC", ptr, ptr)
    release = api(u, "ReleaseDC", c.c_int, ptr, ptr)
    paint = api(u, "FillRect", c.c_int, ptr, c.POINTER(rect), ptr)
    brush = api(g, "CreateSolidBrush", ptr, w.DWORD)
    font = api(g, "GetStockObject", ptr, c.c_int)
    select = api(g, "SelectObject", ptr, ptr, ptr)
    text = api(u, "DrawTextW", c.c_int, ptr, w.LPCWSTR, c.c_int, c.POINTER(rect), w.UINT)
    color = api(g, "SetTextColor", w.DWORD, ptr, w.DWORD)
    mode = api(g, "SetBkMode", c.c_int, ptr, c.c_int)
    title = api(u, "GetWindowTextW", c.c_int, ptr, w.LPWSTR, c.c_int)
    post = api(u, "PostMessageW", w.BOOL, ptr, w.UINT, uint, num)
    style = api(u, "GetWindowLongW", w.LONG, ptr, c.c_int)
    position = api(u, "SetWindowPos", w.BOOL, ptr, ptr, *([c.c_int] * 5))
    dpi = api(u, "GetDpiForWindow", w.UINT, ptr) if hasattr(u, "GetDpiForWindow") else lambda h: 96
    adjust = api(u, "AdjustWindowRectExForDpi", w.BOOL, c.POINTER(rect), w.DWORD, w.BOOL, w.DWORD, w.UINT) if hasattr(u, "AdjustWindowRectExForDpi") else None
    classic = api(u, "AdjustWindowRectEx", w.BOOL, c.POINTER(rect), w.DWORD, w.BOOL, w.DWORD)
    last = None

    def frame(h, msg, wp, lp, ident, data):
        nonlocal last
        try:
            if msg == 0x82:  # WM_NCDESTROY
                remove(h, proc, ident)
            elif msg in (0x83, 5, 0x85, 0x86, 0x84, 0xa1, 0xae, 0xaf):
                flags = style(h, -16)
                if flags & 0xc00000 != 0xc00000 or iconic(h) or u.GetMenu(w.HWND(h)):
                    return forward(h, msg, wp, lp)
                scale = (dpi(h) or 96) / 96
                full = bool(zoom(h))
                edge = round((8 if full else 3) * scale)
                bar, button, radius = round(27*scale), round(42*scale), round(14*scale)
                # Preserve native client margins. WinForms uses these to recover RestoreBounds.
                if not full:
                    margins = rect()
                    args = (c.byref(margins), flags, False, style(h, -20))
                    valid = adjust(*args, dpi(h) or 96) if adjust else classic(*args)
                    if valid and margins.right > 0 and -margins.top > margins.right:
                        edge = margins.right
                        bar = -margins.top - edge
                if msg == 0x83 and lp:  # WM_NCCALCSIZE
                    r = c.cast(lp, c.POINTER(rect)).contents
                    r.left += edge
                    r.right -= edge
                    r.top += edge + bar
                    r.bottom -= edge
                    return 0
                r = rect()
                bounds(h, c.byref(r))
                width, height = r.right-r.left, r.bottom-r.top
                if msg == 5 and width > 60 and height > 60:
                    key = (width, height, full, radius)
                    if last != key:
                        last = key
                        if full:
                            region(h, None, True)
                        else:
                            top = rounded(0, 0, width+1, height+1, radius*2, radius*2)
                            bottom = box(0, radius, width, height)
                            if top and bottom and union(top, top, bottom, 2) and region(h, top, True):
                                top = None  # Windows owns the region after success.
                            if top:
                                delete(top)
                            if bottom:
                                delete(bottom)
                elif msg in (0x85, 0x86, 0xae, 0xaf):
                    dc = dc_for(h)
                    if dc:
                        bg = brush(0x261a10)
                        old = select(dc, font(17))
                        try:
                            for band in ((0,0,width,edge+bar),(0,edge+bar,edge,height),
                                         (width-edge,edge+bar,width,height),(edge,height-edge,width-edge,height)):
                                paint(dc, c.byref(rect(*band)), bg)
                            mode(dc, 1)
                            color(dc, 0xefe5da)
                            caption = c.create_unicode_buffer(300)
                            title(h, caption, len(caption))
                            right = width-edge
                            text(dc, caption.value, -1, c.byref(rect(radius,edge,right-3*button,edge+bar)), 0x8824)
                            for i, label in enumerate(("×", "❐" if full else "□", "–")):
                                x = right-(i+1)*button
                                text(dc, label, -1, c.byref(rect(x,edge,x+button,edge+bar)), 0x25)
                        finally:
                            select(dc, old)
                            delete(bg)
                            release(h, dc)
                    return 1 if msg == 0x86 else 0
                elif msg == 0x84:  # WM_NCHITTEST
                    x, y = c.c_short(lp).value-r.left, c.c_short(lp >> 16).value-r.top
                    if not full and flags & 0x40000:
                        side = -1 if x < edge else 1 if x >= width-edge else 0
                        if y < edge:
                            return 13 if side < 0 else 14 if side > 0 else 12
                        if y >= height-edge:
                            return 16 if side < 0 else 17 if side > 0 else 15
                        if side:
                            return 10 if side < 0 else 11
                    if y < edge + bar:
                        slot = (width-edge-1-x) // button
                        if slot == 0:
                            return 20
                        if slot == 1 and flags & 0x10000:
                            return 9
                        if slot == 2 and flags & 0x20000:
                            return 8
                        return 2
                    return 1
                elif msg == 0xa1 and wp in (8,9,20):
                    post(h, 0x112, {8:0xf020, 9:0xf120 if full else 0xf030, 20:0xf060}[wp], 0)
                    return 0
        except Exception:
            logging.exception("Falha na moldura da janela")
        return forward(h, msg, wp, lp)

    proc = callback(frame)
    if install(hwnd, proc, 311, 0):
        owner._desktop_frame_ref = proc
        owner._desktop_frame_hwnd = hwnd
        position(hwnd, None, 0, 0, 0, 0, 0x37)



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
