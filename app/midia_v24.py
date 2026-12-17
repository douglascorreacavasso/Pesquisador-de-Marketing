"""V2.4: análise de arquivos locais autorizados, sem download nem publicação."""
import base64, binascii, hashlib, io, json, shutil, subprocess, tempfile
from pathlib import Path
from PIL import Image, ImageOps

MAX_BYTES=8_000_000
MAX_PIXELS=20_000_000
def capabilities():
    return {"image":"Pillow", "ocr":bool(shutil.which("tesseract")), "video_probe":bool(shutil.which("ffprobe"))}

def decode(value):
    if not isinstance(value,str) or len(value)>10_666_672: raise ValueError("Arquivo excede 8 MB.")
    try: data=base64.b64decode(value,validate=True)
    except (ValueError,binascii.Error) as e: raise ValueError("Base64 inválido.") from e
    if not data or len(data)>MAX_BYTES: raise ValueError("Arquivo vazio ou excede 8 MB.")
    return data

def image_info(data):
    with Image.open(io.BytesIO(data)) as original:
        if original.width*original.height>MAX_PIXELS: raise ValueError("Imagem acima de 20 MP.")
        fmt=original.format
        if fmt not in {"PNG","JPEG","WEBP","GIF","BMP","TIFF"}: raise ValueError("Formato de imagem não aceito.")
        im=ImageOps.exif_transpose(original).convert("RGB")
        w,h=im.size
        im.thumbnail((160,160))
        quantized=im.quantize(colors=6)
        palette=quantized.getpalette()
        colors=[{"hex":"#%02X%02X%02X"%tuple(palette[3*i:3*i+3]),"fraction":round(n/(im.width*im.height),4)}
                for n,i in sorted(quantized.getcolors(),reverse=True)]
        return {"format":fmt,"width":w,"height":h,"palette":colors,"palette_method":"quantização RGB; primeira imagem/quadro"}

def run_tool(name,args,timeout):
    path=shutil.which(name)
    if not path: return {"state":"unavailable","reason":name+" não instalado no PATH"}
    try:
        proc=subprocess.run([path,*args],capture_output=True,timeout=timeout,check=False)
    except subprocess.TimeoutExpired:
        return {"state":"failed","reason":"Tempo limite excedido"}
    if proc.returncode!=0: return {"state":"failed","reason":"Motor retornou erro; confira formato, idiomas e instalação"}
    if len(proc.stdout)>1_000_000: return {"state":"failed","reason":"Saída excede limite"}
    return {"state":"ok","output":proc.stdout.decode("utf-8",errors="replace")}

def analyze_file(value,kind,authorized,language="por+eng"):
    if authorized is not True: raise ValueError("Confirme autorização para analisar o arquivo local.")
    if kind not in ("image","ocr","video"): raise ValueError("Tipo de análise inválido.")
    if language not in ("por","eng","por+eng"): raise ValueError("Idioma inválido.")
    data=decode(value)
    out={"kind":kind,"size_bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"state":"ok","stored":False}
    if kind in ("image","ocr"):
        out.update(image_info(data))
        if kind=="ocr":
            with tempfile.TemporaryDirectory() as td:
                path=Path(td)/"image.png"
                with Image.open(io.BytesIO(data)) as im: ImageOps.exif_transpose(im).convert("RGB").save(path)
                r=run_tool("tesseract",[str(path),"stdout","-l",language],30)
                if r["state"]=="ok": r["text"]=r.pop("output")[:50000]
                out["ocr"]=r
                out["state"]=r["state"]
    else:
        # ffprobe recebe arquivo temporário local; whitelist impede protocolos de rede.
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"video.bin"; path.write_bytes(data)
            r=run_tool("ffprobe",["-v","error","-protocol_whitelist","file,pipe","-show_entries","format=format_name,duration,size:stream=codec_type,codec_name,width,height,r_frame_rate","-of","json",str(path)],25)
            if r["state"]=="ok":
                try: r["metadata"]=json.loads(r.pop("output"))
                except ValueError: r={"state":"failed","reason":"Resposta de metadados inválida"}
            out["probe"]=r; out["state"]=r["state"]
    return out
