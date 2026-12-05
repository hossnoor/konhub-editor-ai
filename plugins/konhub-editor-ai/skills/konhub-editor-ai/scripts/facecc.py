"""كاشف الوجه (Haar) — V1.9: نسخة الملف مضمّنة بالبلاقن، لأن بعض إصدارات OpenCV (5.x) نزلت بدون ملفات الـcascade
وكان `cut` يطيح بخطأ detectMultiScale. يجرّب ملف OpenCV أول، وإذا ناقص يستخدم النسخة اللي هنا."""
import os, cv2
_HERE = os.path.dirname(os.path.abspath(__file__)); _CC = None
def load():
    global _CC
    if _CC is not None: return _CC
    for p in [getattr(getattr(cv2, "data", None), "haarcascades", "") + "haarcascade_frontalface_default.xml",
              os.path.join(_HERE, "haarcascade_frontalface_default.xml")]:
        if p and os.path.exists(p):
            c = cv2.CascadeClassifier(p)
            if not c.empty(): _CC = c; return c
    raise RuntimeError("ملف كاشف الوجه ناقص (haarcascade_frontalface_default.xml)")
