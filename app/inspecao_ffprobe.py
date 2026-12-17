"""Inspeção opcional de cabeçalhos com FFprobe local; não prova decodificação integral."""
import json
import shutil
import subprocess
from pathlib import Path
from .preflight_midia import preflight, _path

def inspecionar(root, manifest, *, timeout=15):
    report = preflight(root, manifest)
    exe = shutil.which("ffprobe")
    if not exe:
        raise RuntimeError("FFprobe não encontrado no PATH; inspeção indisponível")
    if not 0 < timeout <= 60:
        raise ValueError("Timeout inválido")
    root = Path(root).resolve(strict=True)
    out = []
    for asset in report["assets"]:
        path = _path(root, asset["path"])
        args = [exe, "-v", "error", "-protocol_whitelist", "file",
                "-format_whitelist", "mov,mp4,m4a,3gp,3g2,mj2,matroska,webm,wav,mp3,ogg,png_pipe,jpeg_pipe,webp_pipe",
                "-show_entries", "stream=codec_type,codec_name,width,height,duration:format=format_name,duration,size",
                "-of", "json", "-i", str(path)]
        try:
            result = subprocess.run(args, capture_output=True, check=True, timeout=timeout)
        except subprocess.TimeoutExpired as exc:
            raise ValueError("Tempo de inspeção excedido: " + asset["path"]) from exc
        except subprocess.CalledProcessError as exc:
            raise ValueError("Formato não reconhecido pelo FFprobe: " + asset["path"]) from exc
        if len(result.stdout) > 1024 * 1024:
            raise ValueError("Resposta FFprobe excede limite")
        info = json.loads(result.stdout)
        streams = info.get("streams", [])
        expected = "audio" if asset["kind"] == "audio" else "video"
        if not any(s.get("codec_type") == expected for s in streams):
            raise ValueError("Tipo de fluxo incompatível: " + asset["path"])
        out.append({"path":asset["path"], "sha256":asset["sha256"], "streams":streams, "format":info.get("format", {})})
    preflight(root, manifest)
    return {"schema":"MediaInspection/1", "estado":"cabecalhos_inspecionados",
            "assets":out, "publicado":False,
            "limite":"Sem decodificação completa ou validação de regras da plataforma"}
