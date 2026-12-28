"""Estúdio editorial desktop local — compositor, calendário, revisão e entrega assistida."""
import calendar
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from .editorial import Editorial, criar_rascunho, CANAIS
from .experiencia import pasta_dados
from .cain_preflight import preflight as caption_preflight, feedback as caption_feedback
from .tema import instalar
from .biblioteca_midia import analisar_biblioteca, PERFIS

def main(*, smoke=False, capture_dir=None):
    root = tk.Tk()
    root.title("Publicador de Marketing | Estúdio editorial CAIN R24.1")
    root.geometry("1280x800")
    root.minsize(950, 650)
    instalar(root, "#59E2D0")
    base = Path(__file__).resolve().parent.parent / "identidade_visual"
    try:
        logo = tk.PhotoImage(file=str(base / "logo.png"))
        root.iconphoto(True, logo)
        if __import__("os").name == "nt":
            root.iconbitmap(str(base / "app.ico"))
    except tk.TclError:
        pass
    q = Editorial(pasta_dados("publicador-marketing") / "editorial-v1.sqlite")
    head = ttk.Frame(root, padding=15)
    head.pack(fill="x")
    ttk.Label(head, text="PUBLICADOR DE MARKETING", font=("Segoe UI", 21, "bold")).pack(side="left")
    ttk.Label(head, text="LOCAL  |  CMP desconectado  |  Nenhum envio", style="Muted.TLabel").pack(side="right")
    body = ttk.Frame(root, padding=(12, 0, 12, 12))
    body.pack(fill="both", expand=True)
    nav = ttk.Frame(body, padding=(0, 0, 12, 0))
    nav.pack(side="left", fill="y")
    deck = ttk.Frame(body)
    deck.pack(side="left", fill="both", expand=True)
    status = tk.StringVar(value="Pronto • dados locais • sem envio externo")
    ttk.Label(root, textvariable=status, padding=8).pack(fill="x")
    views = {}
    def page(name):
        p = ttk.Frame(deck, padding=10)
        views[name] = p
        ttk.Button(nav, text=name, command=lambda: guarded(lambda: show(name))()).pack(fill="x", pady=3)
        ttk.Label(p, text=name, font=("Segoe UI", 18, "bold")).pack(anchor="w", pady=(0, 12))
        return p
    def show(name):
        for v in views.values():
            v.pack_forget()
        views[name].pack(fill="both", expand=True)
        if name in ("Central de comando", "Calendário e fila", "Feed editorial"):
            refresh()
    def guarded(fn):
        def run():
            try:
                fn()
            except Exception as exc:
                status.set("Operação não concluída.")
                messagebox.showerror("Publicador", str(exc), parent=root)
        return run
    def put(widget, text):
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", text)
        widget.configure(state="disabled")
    home = page("Central de comando")
    summary = tk.StringVar()
    ttk.Label(home, textvariable=summary, font=("Segoe UI", 15), wraplength=740).pack(anchor="w", pady=12)
    ttk.Label(home, text="Fluxo: composição → revisão → calendário → pacote ZIP para entrega assistida.\nA exportação não comprova publicação.", wraplength=740).pack(anchor="w")
    comp = page("Compositor")
    values = {}
    form = ttk.Frame(comp)
    form.pack(side="top",fill="x")
    for i, (label, key, default) in enumerate([
        ("Campanha", "campanha", ""), ("Intenção única", "intencao", ""),
        ("Canal", "canal", "Instagram"), ("Conta (referência)", "conta", ""),
        ("Horário ISO com fuso", "horario", datetime.now().astimezone().isoformat(timespec="minutes"))]):
        ttk.Label(form, text=label).grid(row=i, column=0, sticky="w", pady=4)
        v = tk.StringVar(value=default)
        values[key] = v
        widget = ttk.Combobox(form, textvariable=v, values=CANAIS, state="readonly") if key == "canal" else ttk.Entry(form, textvariable=v)
        widget.grid(row=i, column=1, sticky="ew", padx=8, pady=4)
    ttk.Label(form,text="Limite editorial local (caracteres, opcional)").grid(row=5,column=0,sticky="w",pady=4)
    caption_limit=tk.StringVar(value="")
    ttk.Entry(form,textvariable=caption_limit).grid(row=5,column=1,sticky="ew",padx=8,pady=4)
    form.columnconfigure(1, weight=1)
    split = ttk.Frame(comp)
    split.pack(fill="both",expand=True,pady=10)
    left = ttk.Frame(split);left.pack(side="left",fill="both",expand=True,padx=(0,12))
    right = ttk.Frame(split);right.pack(side="left",fill="both",expand=True)
    ttk.Label(left,text="COMPOSIÇÃO",style="Section.TLabel").pack(anchor="w")
    legenda = tk.Text(left,height=8,wrap="word",width=42)
    legenda.pack(fill="both",expand=True)
    ttk.Label(right,text="PRÉVIA EDITORIAL • estimativa local",style="Section.TLabel").pack(anchor="w")
    preview = tk.Text(right,height=8,width=38,wrap="word",state="disabled")
    preview.pack(fill="both",expand=True)
    def update_preview(*_):
        put(preview,values["canal"].get()+" / "+values["conta"].get()+"\n\n"+legenda.get("1.0","end-1c"))
    legenda.bind("<KeyRelease>",update_preview)
    for k in ("canal","conta"):
        values[k].trace_add("write",update_preview)
    media = page("Biblioteca e mídia")
    folder, manifest = tk.StringVar(), tk.StringVar()
    def choose(var, pick):
        x = pick()
        if x:
            var.set(x)
    for label, var, pick in [("Pasta de mídias", folder, lambda: filedialog.askdirectory(parent=root)),
                              ("Manifesto JSON", manifest, lambda: filedialog.askopenfilename(parent=root, filetypes=[("JSON","*.json")]))]:
        ttk.Label(media, text=label).pack(anchor="w")
        line = ttk.Frame(media)
        line.pack(fill="x", pady=5)
        ttk.Entry(line, textvariable=var).pack(side="left", fill="x", expand=True)
        ttk.Button(line, text="Selecionar", command=lambda v=var,p=pick: choose(v,p)).pack(side="right", padx=5)
    ttk.Label(media, text="O manifesto é opcional para texto. Arquivos não são copiados ao banco; mantenha a pasta original para revisão e exportação.").pack(anchor="w")
    profile = tk.StringVar(value="Sem perfil")
    ttk.Combobox(media,textvariable=profile,values=("Sem perfil",)+tuple(PERFIS),state="readonly").pack(anchor="w",pady=4)
    thumb = ttk.Label(media,text="Miniatura local")
    thumb.pack(anchor="w",pady=4)
    media_report = tk.Text(media, height=12, wrap="word", state="disabled")
    def read_manifest():
        if not manifest.get():
            return None
        f = Path(manifest.get())
        if f.stat().st_size > 1024*1024:
            raise ValueError("Manifesto excede 1 MiB")
        return json.loads(f.read_text(encoding="utf-8"))
    def generate_manifest():
        from tkinter import simpledialog
        from .preflight_midia import gerar_manifesto
        directory = folder.get() or filedialog.askdirectory(parent=root)
        if not directory:
            return
        paths = filedialog.askopenfilenames(parent=root, initialdir=directory, title="Selecione mídias na pasta")
        if not paths:
            return
        rights = simpledialog.askstring("Direitos de uso", "Referência de direitos declarada para os arquivos:", parent=root)
        if rights is None:
            return
        output = filedialog.asksaveasfilename(parent=root, defaultextension=".json", filetypes=[("JSON","*.json")])
        if not output:
            return
        m = gerar_manifesto(directory, list(paths), rights)
        with Path(output).open("x", encoding="utf-8") as stream:
            json.dump(m, stream, ensure_ascii=False, indent=2)
        folder.set(directory)
        manifest.set(output)
        put(media_report, json.dumps(m, ensure_ascii=False, indent=2))
        status.set("Manifesto gerado e verificado localmente.")
    def inspect():
        m = read_manifest()
        if not folder.get() or m is None:
            raise ValueError("Selecione pasta e manifesto")
        from .preflight_midia import preflight
        put(media_report, json.dumps(preflight(folder.get(), m), ensure_ascii=False, indent=2))
        status.set("Integridade local verificada.")
    def probe():
        import threading
        import queue
        m = read_manifest()
        if not folder.get() or m is None:
            raise ValueError("Selecione pasta e manifesto")
        location = folder.get()
        chosen_profile = profile.get()
        results = queue.Queue()
        probe_button.configure(state="disabled")
        status.set("Inspecionando cabeçalhos com FFprobe…")
        def worker():
            try:
                results.put((True, analisar_biblioteca(location,m,pasta_dados("publicador-marketing")/"miniaturas",chosen_profile)))
            except Exception as e:
                results.put((False, str(e)))
        def poll():
            try:
                ok, value = results.get_nowait()
            except queue.Empty:
                root.after(100, poll)
                return
            put(media_report, json.dumps(value, ensure_ascii=False, indent=2))
            if ok:
                item = next((a for a in value["assets"] if a.get("miniatura")),None)
                if item:
                    photo = tk.PhotoImage(file=item["miniatura"])
                    thumb.configure(image=photo,text="")
                    thumb.image = photo
            status.set("Cabeçalhos inspecionados." if ok else "Inspeção indisponível ou rejeitada.")
            probe_button.configure(state="normal")
        threading.Thread(target=worker, daemon=True).start()
        root.after(100, poll)
    actions = ttk.Frame(media)
    actions.pack(fill="x", pady=10)
    ttk.Button(actions, text="Verificar integridade", command=guarded(inspect)).pack(side="left")
    probe_button = ttk.Button(actions, text="Inspecionar FFprobe", command=guarded(probe))
    probe_button.pack(side="left", padx=8)
    ttk.Button(actions, text="Gerar manifesto", command=guarded(generate_manifest)).pack(side="left", padx=5)
    ttk.Button(actions, text="Limpar seleção", command=lambda: (folder.set(""), manifest.set(""), put(media_report,""))).pack(side="left")
    media_report.pack(fill="both", expand=True)
    def revisar_limite():
        raw=caption_limit.get().strip()
        if not raw:return True
        if not raw.isdigit():raise ValueError("Limite local deve ser um número inteiro.")
        # Before reading account, media, or any queue data.
        original=legenda.get("1.0","end-1c")
        r=caption_preflight(original,int(raw),values["campanha"].get() or "local")
        if r["estado"]=="adequado":return True
        msg=["Pré-flight local: "+r["estado"],"Rascunho original mantido. Nada registrado, agendado ou publicado."]
        for i,a in enumerate(r["alternativas"],1):
            msg.append("Alternativa "+str(i)+" — recibo "+a.get("receipt","baseline, sem CAIN"))
            msg.extend("Parte "+str(j)+": "+part for j,part in enumerate(a["partes"],1))
        put(preview,"\n\n".join(msg))
        status.set("Limite excedido; revise os rascunhos sugeridos manualmente.")
        return False
    def avaliar_cain():
        from tkinter import simpledialog
        receipt=simpledialog.askstring("Feedback CAIN","Recibo da alternativa mostrada:",parent=root)
        if not receipt:return
        verdict=messagebox.askyesnocancel("Feedback CAIN","Divisão útil? Sim ou Não. Não aprova publicação.",parent=root)
        if verdict is not None:
            caption_feedback(receipt,verdict)
            status.set("Feedback editorial registrado no grafo CAIN separado.")
    ttk.Button(comp,text="Avaliar proposta CAIN",command=guarded(avaliar_cain)).pack(anchor="e")
    def save():
        if not revisar_limite():return
        m = read_manifest()
        if m is not None and not folder.get():
            raise ValueError("Selecione a pasta da mídia")
        d = criar_rascunho(**{k:v.get() for k,v in values.items()}, legenda=legenda.get("1.0","end-1c"),
                           root=folder.get() or None, manifest=m)
        ident = q.registrar(d, folder.get() or None)
        status.set("Rascunho registrado: " + ident[:12])
        show("Calendário e fila")
    ttk.Button(comp, text="Registrar rascunho", style="Accent.TButton", command=guarded(save)).pack(anchor="e", pady=10)
    cal = page("Calendário e fila")
    now = datetime.now(timezone.utc)
    month = tk.StringVar(value=now.strftime("%Y-%m"))
    filter_channel = tk.StringVar(value="Todos")
    row = ttk.Frame(cal)
    row.pack(fill="x")
    ttk.Label(row, text="Mês UTC (AAAA-MM)").pack(side="left")
    ttk.Entry(row, textvariable=month, width=10).pack(side="left", padx=6)
    ttk.Combobox(row, textvariable=filter_channel, values=("Todos",)+CANAIS, state="readonly", width=15).pack(side="left")
    ttk.Button(row, text="Atualizar", command=guarded(lambda:refresh())).pack(side="left", padx=5)
    def move_month(delta):
        d = datetime.strptime(month.get(), "%Y-%m")
        n = d.year*12+d.month-1+delta
        month.set(f"{n//12:04d}-{n%12+1:02d}")
        refresh()
    ttk.Button(row, text="‹", command=guarded(lambda:move_month(-1))).pack(side="left")
    ttk.Button(row, text="›", command=guarded(lambda:move_month(1))).pack(side="left")
    grid = ttk.Frame(cal)
    grid.pack(fill="x", pady=8)
    cols = ("due","campanha","canal","conta","state")
    table = ttk.Treeview(cal, columns=cols, show="headings", selectmode="browse", height=7)
    for key, label, width in zip(cols,("Horário UTC","Campanha","Canal","Conta","Estado"),(175,145,110,110,115)):
        table.heading(key,text=label)
        table.column(key,width=width)
    table.pack(fill="both",expand=True)
    detail = tk.Text(cal, height=8, wrap="word",state="disabled")
    detail.pack(fill="x",pady=6)
    feed = page("Feed editorial")
    ttk.Label(feed,text="Publicações locais no mês selecionado • não representa feed remoto").pack(anchor="w")
    feed_text = tk.Text(feed,wrap="word",state="disabled")
    feed_text.pack(fill="both",expand=True,pady=10)
    selected_rows = {}
    def selection():
        ids = table.selection()
        if not ids:
            raise ValueError("Selecione uma tarefa")
        return ids[0]
    def detail_selected(_=None):
        ids = table.selection()
        if ids:
            r = selected_rows[ids[0]]
            put(detail, json.dumps(r,ensure_ascii=False,indent=2))
    table.bind("<<TreeviewSelect>>",detail_selected)
    drag = {"id":None}
    def drag_start(event):
        drag["id"] = table.identify_row(event.y) or None
    def drop(event):
        ident = drag.pop("id", None)
        target = root.winfo_containing(event.x_root,event.y_root)
        day = getattr(target,"editorial_day",None)
        if not ident or not day or ident not in selected_rows:
            return
        old = datetime.fromisoformat(selected_rows[ident]["due"])
        target_date = datetime.strptime(month.get(),"%Y-%m")
        due = old.replace(year=target_date.year,month=target_date.month,day=day)
        if messagebox.askyesno("Reagendar",f"Mover para {due.isoformat()}? A aprovação será invalidada.",parent=root):
            q.reagendar(ident,due.isoformat(),root=folder.get() or None)
            refresh()
    table.bind("<ButtonPress-1>",drag_start,add="+")
    table.bind("<ButtonRelease-1>",lambda event: guarded(lambda:drop(event))(),add="+")
    def refresh():
        start = datetime.strptime(month.get(),"%Y-%m").replace(tzinfo=timezone.utc)
        end = (start.replace(day=28)+timedelta(days=4)).replace(day=1)
        rows = q.agenda(start.isoformat(),end.isoformat(), None if filter_channel.get()=="Todos" else filter_channel.get())
        selected_rows.clear()
        table.delete(*table.get_children())
        count = {}
        states = {}
        for r in rows:
            d = r["draft"]
            selected_rows[r["id"]] = r
            count[int(r["due"][8:10])] = count.get(int(r["due"][8:10]),0)+1
            states[r["state"]] = states.get(r["state"],0)+1
            table.insert("","end",iid=r["id"],values=(r["due"][:19],d["campanha"],d["canal"],d["conta"],r["state"]))
        for w in grid.winfo_children():
            w.destroy()
        for i,name in enumerate(("Seg","Ter","Qua","Qui","Sex","Sáb","Dom")):
            grid.columnconfigure(i,weight=1)
            ttk.Label(grid,text=name).grid(row=0,column=i,sticky="ew")
        for i,week in enumerate(calendar.monthcalendar(start.year,start.month),1):
            for j,day in enumerate(week):
                if day:
                    cell = ttk.Label(grid,text=f"{day:02d}  ·  {count.get(day,0)}",padding=5,relief="groove")
                    cell.editorial_day = day
                    cell.grid(row=i,column=j,sticky="nsew",padx=2,pady=2)
        slots = {}
        for r in rows:
            if r["state"] == "cancelled":
                continue
            d = r["draft"]
            key = (r["due"], d["canal"], d["conta"])
            slots[key] = slots.get(key, 0) + 1
        conflicts = sum(n - 1 for n in slots.values() if n > 1)
        summary.set(f"Mês {month.get()} UTC • {len(rows)} tarefas • {conflicts} coincidências de horário/conta/canal\n" + "  |  ".join(f"{k}: {v}" for k,v in sorted(states.items())))
        put(detail,"Arraste uma linha para um dia do calendário ou use Reagendar. A revisão anterior fica no histórico.")
        put(feed_text,"\n\n".join(f"{r['draft']['canal']}  •  {r['state']}  •  {r['due']}\n{r['draft']['campanha']} / {r['draft']['conta']}\n{r['draft']['legenda']}" for r in rows) or "Nenhuma publicação no mês.")
    def approve():
        ident = selection()
        r = selected_rows[ident]
        d = r["draft"]
        if messagebox.askyesno("Aprovação local",f"Aprovar revisão {ident}?\n{d['canal']} / {d['conta']}\n{d['legenda']}\n\nSem envio externo.",parent=root):
            q.aprovar_editorial(ident,ident,root=folder.get() or None)
            refresh()
    def cancel():
        ident = selection()
        if messagebox.askyesno("Cancelar","Cancelar esta tarefa ainda não entregue?",parent=root):
            q.cancelar_editorial(ident)
            refresh()
    def export():
        ident = selection()
        dest = filedialog.asksaveasfilename(parent=root,defaultextension=".zip",filetypes=[("Pacote ZIP","*.zip")])
        if dest:
            q.exportar_assistido(ident,dest,root=folder.get() or None)
            refresh()
            status.set("Pacote ZIP criado. Nenhuma publicação realizada.")
    def history():
        put(detail,json.dumps(q.linhagem(selection()),ensure_ascii=False,indent=2))
    def review():
        q.enviar_revisao(selection()); refresh()
    def schedule():
        q.agendar_editorial(selection()); refresh()
    def reschedule():
        from tkinter import simpledialog
        ident = selection()
        value = simpledialog.askstring("Reagendar", "Novo horário ISO com fuso (invalida aprovação):", initialvalue=selected_rows[ident]["due"], parent=root)
        if value:
            q.reagendar(ident,value,root=folder.get() or None); refresh()
    bar = ttk.Frame(cal)
    bar.pack(fill="x")
    for label,fn in [("Enviar revisão",review),("Aprovar",approve),("Agendar",schedule),("Reagendar",reschedule),("Cancelar",cancel),("Exportar ZIP",export),("Histórico",history)]:
        ttk.Button(bar,text=label,command=guarded(fn)).pack(side="left",padx=3)
    if capture_dir is not None:
        # Base de teste isolada pela CI. Não publicar nem alterar base do operador.
        for i,(channel,state) in enumerate((("Instagram","scheduled"),("YouTube","review"),("Facebook","draft"))):
            due=datetime.now(timezone.utc).replace(day=10+i,hour=13,minute=0,second=0,microsecond=0)
            d=criar_rascunho(campanha="Campanha de teste",intencao=f"fixture-{i}",canal=channel,conta="conta-ficticia",horario=due.isoformat(),legenda="Conteúdo sintético para comprovação do estúdio.")
            ident=q.registrar(d)
            if state!="draft":q.enviar_revisao(ident)
            if state=="scheduled":q.aprovar_editorial(ident,ident);q.agendar_editorial(ident)
        values["campanha"].set("Campanha de teste");values["conta"].set("conta-ficticia")
        legenda.insert("1.0","Conteúdo sintético — prévia da composição local.")
        update_preview()
    show("Central de comando")
    if smoke:
        try:
            for name in views:
                show(name)
                root.update_idletasks()
                root.update()
                if capture_dir is not None:
                    import subprocess
                    dest=Path(capture_dir);dest.mkdir(parents=True,exist_ok=True)
                    filename=f"{list(views).index(name)+1:02d}.png"
                    subprocess.run(["import","-window","root",str(dest/filename)],check=True,timeout=20)
        finally:
            root.destroy()
        return
    root.mainloop()

if __name__ == "__main__":
    main()
