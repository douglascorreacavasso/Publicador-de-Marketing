"""Biblioteca local: metadados, miniaturas reais e perfis limitados/versionados."""
import math
import shutil
import subprocess
import tempfile
from pathlib import Path
from .inspecao_ffprobe import inspecionar
from .preflight_midia import _path, preflight

PERFIS = {
    "Instagram Reels": {"min":3,"max":900,"codec":("h264","hevc"),"container":"mov",
        "source":"https://www.postman.com/meta/instagram/documentation/6yqw8pt/instagram-api",
        "version":"2026-12-17","scope":"Reels: duração, codec e contêiner; proporção 9:16 recomendada"},
    "YouTube (conta padrão)": {"min":0,"max":900,"codec":None,"container":None,
        "source":"https://support.google.com/youtube/answer/71673",
        "version":"2026-12-17","scope":"Limite de duração de conta não verificada; não valida aceitação integral"}
}
def avaliar_perfil(asset, profile):
    if profile not in PERFIS:
        return {"estado":"sem_perfil_verificado","erros":[],"avisos":["Canal/tipo ainda não possui perfil."]}
    p = PERFIS[profile]
    errors, warnings = [], []
    stream = next((s for s in asset.get("streams",[]) if s.get("codec_type")=="video"),None)
    fmt = asset.get("format",{})
    if asset.get("kind") != "video" or stream is None:
        errors.append("Perfil exige vídeo")
    else:
        try:
            duration=float(fmt.get("duration") or stream.get("duration"))
            if not math.isfinite(duration) or duration<=0 or not p["min"]<=duration<=p["max"]:
                errors.append("Duração fora do intervalo do perfil")
        except (ValueError,TypeError):
            errors.append("Duração não disponível")
        if p["codec"] and stream.get("codec_name") not in p["codec"]:
            errors.append("Codec fora do perfil")
        if p["container"] and p["container"] not in str(fmt.get("format_name","")).split(","):
            errors.append("Contêiner fora do perfil")
        w,h=stream.get("width"),stream.get("height")
        if not isinstance(w,int) or not isinstance(h,int) or w<=0 or h<=0:
            errors.append("Resolução indisponível")
        elif profile=="Instagram Reels" and abs(w/h-9/16)>0.02:
            warnings.append("Proporção 9:16 recomendada")
    return {"estado":"incompativel" if errors else "criterios_parciais_atendidos",
            "perfil":profile,"versao":p["version"],"fonte":p["source"],"escopo":p["scope"],
            "erros":errors,"avisos":warnings}

def analisar_biblioteca(root, manifest, cache, profile="Sem perfil"):
    """Não converte originais nem envia. Cache separado, miniatura de um quadro."""
    info=inspecionar(root,manifest)
    exe=shutil.which("ffmpeg")
    if not exe:
        raise RuntimeError("FFmpeg ausente no PATH")
    root=Path(root).resolve(strict=True)
    cache=Path(cache)
    cache.mkdir(parents=True,exist_ok=True)
    cache=cache.resolve()
    if cache==root or cache.is_relative_to(root):
        raise ValueError("Cache deve ficar fora da pasta de mídias")
    items=[]
    by_path={m["path"]:m for m in manifest["assets"]}
    for asset in info["assets"]:
        meta=dict(asset)
        src=by_path[asset["path"]]
        meta["kind"]=src["kind"]
        meta["validacao"]=avaliar_perfil(meta,profile)
        if src["kind"] in ("image","video"):
            path=_path(root,src["path"])
            target=cache/(asset["sha256"]+".png")
            with tempfile.TemporaryDirectory(dir=cache) as tmp:
                out=Path(tmp)/"thumb.png"
                args=[exe,"-nostdin","-v","error","-protocol_whitelist","file",
                      "-format_whitelist","mov,mp4,m4a,3gp,3g2,mj2,matroska,webm,png_pipe,jpeg_pipe,webp_pipe",
                      "-threads","1","-i",str(path),"-map","0:v:0","-frames:v","1",
                      "-filter_threads","1","-vf","scale=320:180:force_original_aspect_ratio=decrease",
                      "-threads","1",str(out)]
                try:
                    subprocess.run(args,check=True,capture_output=True,timeout=20)
                except (subprocess.CalledProcessError,subprocess.TimeoutExpired) as exc:
                    raise ValueError("Falha ao extrair miniatura: "+src["path"]) from exc
                if not out.is_file() or not 0<out.stat().st_size<=1024*1024:
                    raise ValueError("Miniatura inválida")
                out.replace(target)
            meta["miniatura"]=str(target)
        items.append(meta)
    preflight(root,manifest)
    return {"schema":"MediaLibraryInspection/1","assets":items,"publicado":False,
            "limite":"Perfis parciais, não homologação de plataforma"}
