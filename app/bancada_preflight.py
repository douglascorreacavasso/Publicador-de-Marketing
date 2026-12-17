"""Bancada desktop experimental de pré-flight. Sem rede e sem alteração de mídias."""
import json
import queue
import threading
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from .preflight_midia import preflight

def main():
    root = tk.Tk()
    root.title("Publicador de Marketing | Pré-flight de mídias")
    root.geometry("900x620")
    root.minsize(680, 470)
    root.configure(bg="#0A1420")
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure("TFrame", background="#111F2E")
    style.configure("TLabel", background="#111F2E", foreground="#E8F3F7")
    style.configure("TButton", padding=8)
    style.configure("Accent.TButton", background="#59E2D0", foreground="#0A1420")
    base = Path(__file__).resolve().parent.parent / "identidade_visual"
    try:
        logo = tk.PhotoImage(file=str(base / "logo.png"))
        root.iconphoto(True, logo)
    except tk.TclError:
        pass
    panel = ttk.Frame(root, padding=20)
    panel.pack(fill="both", expand=True, padx=12, pady=12)
    ttk.Label(panel, text="Pré-flight de mídias", font=("Segoe UI", 24, "bold")).pack(anchor="w")
    ttk.Label(panel, text="Integridade local • sem publicação • sem verificação de codecs").pack(anchor="w", pady=(0, 18))
    folder = tk.StringVar()
    manifest = tk.StringVar()
    status = tk.StringVar(value="Selecione a pasta de mídias e seu manifesto.")
    def row(label, var, pick):
        ttk.Label(panel, text=label).pack(anchor="w")
        line = ttk.Frame(panel)
        line.pack(fill="x", pady=(4, 10))
        ttk.Entry(line, textvariable=var).pack(side="left", fill="x", expand=True)
        ttk.Button(line, text="Selecionar", command=lambda: choose(var, pick)).pack(side="right", padx=(8, 0))
    def choose(var, pick):
        value = pick()
        if value:
            var.set(value)
    row("Pasta de mídias", folder, lambda: filedialog.askdirectory(parent=root))
    row("Manifesto MediaManifest/1", manifest, lambda: filedialog.askopenfilename(parent=root, filetypes=[("JSON", "*.json")]))
    output = tk.Text(panel, wrap="word", bg="#0A1420", fg="#E8F3F7", state="disabled", height=10)
    messages = queue.Queue()
    def render(text):
        output.configure(state="normal")
        output.delete("1.0", "end")
        output.insert("1.0", text)
        output.configure(state="disabled")
    def poll():
        try:
            ok, value = messages.get_nowait()
        except queue.Empty:
            root.after(100, poll)
            return
        render(value)
        status.set("Integridade verificada; não publicado." if ok else "Rejeitado; consulte o diagnóstico.")
        button.configure(state="normal")
    def run():
        if not folder.get().strip() or not manifest.get().strip():
            messagebox.showwarning("Pré-flight", "Selecione ambos os campos.", parent=root)
            return
        directory, file = Path(folder.get()), Path(manifest.get())
        button.configure(state="disabled")
        status.set("Verificando arquivos localmente…")
        render("")
        def work():
            try:
                if file.stat().st_size > 1024 * 1024:
                    raise ValueError("Manifesto excede 1 MiB")
                result = preflight(directory, json.loads(file.read_text(encoding="utf-8")))
                messages.put((True, json.dumps(result, ensure_ascii=False, indent=2)))
            except Exception as exc:
                messages.put((False, str(exc)))
        threading.Thread(target=work, daemon=True).start()
        root.after(100, poll)
    button = ttk.Button(panel, text="Validar integridade", style="Accent.TButton", command=run)
    button.pack(anchor="w", pady=8)
    ttk.Label(panel, textvariable=status, wraplength=650).pack(anchor="w", pady=6)
    output.pack(fill="both", expand=True)
    root.mainloop()

if __name__ == "__main__":
    main()
