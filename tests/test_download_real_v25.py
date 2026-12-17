"""Executa CLI real contra arquivos sintéticos em servidor isolado; não testa a política de produção HTTPS."""
import os,shutil,subprocess,tempfile,threading,unittest
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from PIL import Image
from app.downloads_v25 import command
@unittest.skipUnless(os.environ.get("PM_REAL_DOWNLOAD")=="1","Ensaio de CLI não solicitado.")
class Downloads(unittest.TestCase):
    def test_real_cli(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); source=root/"src";source.mkdir()
            Image.new("RGB",(32,32),"blue").save(source/"fixture.jpg")
            subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=c=red:s=64x64:d=1","-c:v","libx264","-pix_fmt","yuv420p",str(source/"fixture.mp4")],check=True)
            s=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=str(source)))
            t=threading.Thread(target=s.serve_forever,daemon=True);t.start()
            try:
                for engine,file in (("gallery-dl","fixture.jpg"),("yt-dlp","fixture.mp4")):
                    with self.subTest(engine=engine):
                        exe=shutil.which(engine);self.assertTrue(exe)
                        dest=root/engine;dest.mkdir()
                        address=f"http://127.0.0.1:{s.server_port}/{file}"
                        r=subprocess.run(command(engine,exe,address,dest,2),capture_output=True,timeout=60)
                        self.assertEqual(r.returncode,0,r.stderr.decode(errors="replace"))
                        self.assertTrue(any(p.is_file() and p.suffix==Path(file).suffix for p in dest.rglob("*")))
                        self.assertTrue(any(p.is_file() and p.suffix==".json" for p in dest.rglob("*")))
            finally: s.shutdown();s.server_close();t.join()
