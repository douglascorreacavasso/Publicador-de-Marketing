"""Pré-flight local de mídia aprovada. Não envia, não altera e não autentica aprovação.
Manifesto proposto MediaManifest/1, com limites conservadores ajustáveis.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path, PurePosixPath

MAX_FILES = 100
MAX_BYTES = 512 * 1024 * 1024
EXTENSIONS = {"image": {".png", ".jpg", ".jpeg", ".webp"},
              "video": {".mp4", ".webm"}, "audio": {".wav", ".mp3", ".ogg"}}

def _path(root, value):
    if not isinstance(value, str) or not value or len(value) > 240:
        raise ValueError("Caminho inválido")
    parts = value.split("/")
    if any(not re.fullmatch(r"[\w .-]+", p) or p in (".", "..") or p.endswith((".", " ")) for p in parts):
        raise ValueError("Caminho relativo inseguro")
    if any(p.split(".")[0].upper() in {"CON","PRN","AUX","NUL",*(f"COM{i}" for i in range(1,10)),*(f"LPT{i}" for i in range(1,10))} for p in parts):
        raise ValueError("Nome reservado no Windows")
    path = root
    for part in parts:
        path = path / part
        if path.is_symlink() or (hasattr(path, "is_junction") and path.is_junction()):
            raise ValueError("Link ou junção não permitido")
    resolved = path.resolve(strict=True)
    if not resolved.is_relative_to(root) or not resolved.is_file():
        raise ValueError("Arquivo fora da raiz ou inválido")
    return resolved

def preflight(root, manifest, *, max_bytes=MAX_BYTES):
    """Verifica conteúdo por SHA-256 e tamanho, não decodifica codecs nem prova licença."""
    root = Path(root).resolve(strict=True)
    if not root.is_dir() or not isinstance(manifest, dict) or manifest.get("schema") != "MediaManifest/1":
        raise ValueError("Raiz ou esquema inválido")
    assets = manifest.get("assets")
    if not isinstance(assets, list) or not 1 <= len(assets) <= MAX_FILES:
        raise ValueError("Quantidade de mídias inválida")
    if type(max_bytes) is not int or max_bytes < 1:
        raise ValueError("Limite inválido")
    seen = set()
    total = 0
    result = []
    for item in assets:
        if not isinstance(item, dict):
            raise ValueError("Mídia inválida")
        name = item.get("path")
        path = _path(root, name)
        key = name.casefold()
        if key in seen:
            raise ValueError("Caminho duplicado")
        seen.add(key)
        kind = item.get("kind")
        if not isinstance(kind, str) or kind not in EXTENSIONS or PurePosixPath(name).suffix.lower() not in EXTENSIONS[kind]:
            raise ValueError("Extensão incompatível")
        rights = item.get("rights_ref")
        if not isinstance(rights, str) or not rights.strip() or len(rights) > 500:
            raise ValueError("Referência de direitos obrigatória")
        size = item.get("bytes")
        sha = item.get("sha256")
        if type(size) is not int or not 0 < size <= max_bytes - total:
            raise ValueError("Tamanho declarado inválido ou limite excedido")
        if not isinstance(sha, str) or not re.fullmatch("[0-9a-f]{64}", sha):
            raise ValueError("SHA-256 inválido")
        if path.stat().st_size != size:
            raise ValueError("Tamanho divergente: " + name)
        h = hashlib.sha256()
        count = 0
        with path.open("rb") as f:
            while chunk := f.read(1024 * 1024):
                count += len(chunk)
                if count > size:
                    raise ValueError("Arquivo cresceu durante a leitura")
                h.update(chunk)
        if count != size or h.hexdigest() != sha:
            raise ValueError("Integridade divergente: " + name)
        total += count
        result.append({"path": name, "bytes": count, "sha256": sha, "kind": kind})
    return {"schema": "MediaPreflight/1", "estado": "integridade_verificada_local",
            "assets": result, "total_bytes": total, "publicado": False,
            "limites": ["Não comprova direitos ou aprovação humana", "Não decodifica mídia nem valida regras de canal",
                        "Usar diretório local confiável; revalidar imediatamente antes da entrega"]}

def gerar_manifesto(root, files, rights_ref, *, max_bytes=MAX_BYTES):
    """Gera manifesto a partir de seleção local; não copia nem converte arquivos."""
    original_root = Path(root).absolute()
    root = original_root.resolve(strict=True)
    if not isinstance(rights_ref, str) or not rights_ref.strip() or len(rights_ref) > 500:
        raise ValueError("Informe a referência declarada de direitos")
    if not isinstance(files, (list, tuple)) or not 1 <= len(files) <= MAX_FILES:
        raise ValueError("Selecione de 1 a 100 arquivos")
    if type(max_bytes) is not int or max_bytes < 1:
        raise ValueError("Limite inválido")
    items = []
    total = 0
    for file in files:
        selected = Path(file)
        if not selected.is_absolute():
            selected = root / selected
        # Windows pode fornecer raiz temporária em formato 8.3. Preservar o
        # caminho relativo lexical para que _path ainda rejeite symlinks.
        try:
            relative = selected.relative_to(original_root)
        except ValueError:
            relative = selected.relative_to(root)
        name = relative.as_posix()
        path = _path(root, name)
        suffix = path.suffix.lower()
        kind = next((k for k, ext in EXTENSIONS.items() if suffix in ext), None)
        if kind is None:
            raise ValueError("Extensão não reconhecida: " + name)
        size = path.stat().st_size
        if not 0 < size <= max_bytes - total:
            raise ValueError("Tamanho inválido ou limite excedido")
        h = hashlib.sha256()
        count = 0
        with path.open("rb") as stream:
            while chunk := stream.read(1024 * 1024):
                count += len(chunk)
                if count > size:
                    raise ValueError("Arquivo cresceu durante leitura")
                h.update(chunk)
        if count != size:
            raise ValueError("Tamanho alterado durante leitura")
        total += count
        items.append({"path": name, "kind": kind, "bytes": size,
                      "sha256": h.hexdigest(), "rights_ref": rights_ref.strip()})
    manifest = {"schema":"MediaManifest/1", "assets":items}
    preflight(root, manifest, max_bytes=max_bytes)
    return manifest

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("manifest", type=Path)
    a = p.parse_args()
    try:
        if a.manifest.stat().st_size > 1024 * 1024:
            raise ValueError("Manifesto excede 1 MiB")
        report = preflight(a.root, json.loads(a.manifest.read_text(encoding="utf-8")))
    except (OSError, ValueError) as exc:
        p.exit(2, "Pré-flight rejeitado: " + str(exc) + "\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
