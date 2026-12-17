import base64, io, unittest
from unittest.mock import patch
from PIL import Image
from app.midia_v24 import analyze_file, decode

class Midia(unittest.TestCase):
    def setUp(self):
        f=io.BytesIO(); Image.new("RGB",(24,12),(255,0,0)).save(f,"PNG")
        self.data=base64.b64encode(f.getvalue()).decode()
    def test_image_and_permission(self):
        with self.assertRaises(ValueError): analyze_file(self.data,"image",False)
        d=analyze_file(self.data,"image",True)
        self.assertEqual((d["width"],d["height"]),(24,12))
        self.assertEqual(d["palette"][0]["hex"],"#FF0000")
        self.assertFalse(d["stored"])
        self.assertEqual(len(d["sha256"]),64)
    def test_bad_data(self):
        with self.assertRaises(ValueError): decode("not base64!")
        with self.assertRaises(ValueError): analyze_file(self.data,"remote",True)
    def test_ocr_unavailable(self):
        with patch("app.midia_v24.shutil.which",return_value=None):
            d=analyze_file(self.data,"ocr",True)
            self.assertEqual(d["state"],"unavailable")
    def test_video_unavailable(self):
        with patch("app.midia_v24.shutil.which",return_value=None):
            d=analyze_file(self.data,"video",True)
            self.assertEqual(d["state"],"unavailable")
