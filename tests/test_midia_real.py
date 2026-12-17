"""Testes reais opcionais de ferramentas de mídia, somente em fixtures sintéticas."""
import base64, io, os, shutil, unittest, wave
from PIL import Image, ImageDraw, ImageFont
from app.midia_v24 import analyze_file

@unittest.skipUnless(os.environ.get("PM_REAL_MEDIA")=="1","Ensaio de motores reais não solicitado.")
class RealMedia(unittest.TestCase):
    def test_ocr_real(self):
        self.assertTrue(shutil.which("tesseract"))
        im=Image.new("RGB",(640,180),"white")
        font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",60)
        ImageDraw.Draw(im).text((30,35),"MARKETING",font=font,fill="black")
        f=io.BytesIO();im.save(f,"PNG")
        result=analyze_file(base64.b64encode(f.getvalue()).decode(),"ocr",True,"eng")
        self.assertEqual(result["state"],"ok",result)
        self.assertIn("MARKETING",result["ocr"]["text"].upper())
    def test_ffprobe_real(self):
        self.assertTrue(shutil.which("ffprobe"))
        f=io.BytesIO()
        with wave.open(f,"wb") as w:
            w.setnchannels(1);w.setsampwidth(2);w.setframerate(8000)
            w.writeframes(b"\x00\x00"*8000)
        result=analyze_file(base64.b64encode(f.getvalue()).decode(),"video",True)
        self.assertEqual(result["state"],"ok",result)
        self.assertEqual(result["probe"]["metadata"]["streams"][0]["codec_type"],"audio")
        self.assertAlmostEqual(float(result["probe"]["metadata"]["format"]["duration"]),1.0,places=2)
