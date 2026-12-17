import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from app.biblioteca_midia import analisar_biblioteca, avaliar_perfil
from app.preflight_midia import gerar_manifesto

class TestBiblioteca(unittest.TestCase):
    def test_perfis(self):
        a={"kind":"video","streams":[{"codec_type":"video","codec_name":"h264","width":1080,"height":1920}],
           "format":{"duration":"10","format_name":"mov,mp4"}}
        self.assertEqual(avaliar_perfil(a,"Instagram Reels")["estado"],"criterios_parciais_atendidos")
        a["format"]["duration"]="901"
        self.assertEqual(avaliar_perfil(a,"YouTube (conta padrão)")["estado"],"incompativel")
        self.assertEqual(avaliar_perfil(a,"X")["estado"],"sem_perfil_verificado")
    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"FFmpeg/FFprobe ausentes")
    def test_video_imagem_reais(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)/"midias";root.mkdir()
            cache=Path(t)/"cache"
            ff=shutil.which("ffmpeg")
            video=root/"teste.mp4"
            subprocess.run([ff,"-v","error","-f","lavfi","-i","color=c=blue:s=160x90:r=10:d=4",
                            "-c:v","mpeg4","-threads","1",str(video)],check=True,timeout=20)
            image=root/"foto.png"
            subprocess.run([ff,"-v","error","-i",str(video),"-frames:v","1","-threads","1",str(image)],check=True,timeout=20)
            m=gerar_manifesto(root,[video,image],"fixture sintética")
            result=analisar_biblioteca(root,m,cache,"YouTube (conta padrão)")
            self.assertEqual(len(result["assets"]),2)
            for asset in result["assets"]:
                self.assertTrue(Path(asset["miniatura"]).read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
                self.assertEqual(asset["streams"][0]["width"],160)
            self.assertEqual(result["assets"][0]["validacao"]["estado"],"criterios_parciais_atendidos")
            self.assertEqual(result["assets"][1]["validacao"]["estado"],"incompativel")
