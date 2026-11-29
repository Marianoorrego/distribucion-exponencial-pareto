import os
import shutil
import subprocess
import pymupdf

BASE_DIR = os.path.dirname(__file__)
PPTX = os.path.join(BASE_DIR, "Distribucion_Exponencial_y_Pareto_UTP_2026.pptx")
PREVIEW_DIR = os.path.join(BASE_DIR, "preview_v2")
if os.path.exists(PREVIEW_DIR):
    shutil.rmtree(PREVIEW_DIR)
os.makedirs(PREVIEW_DIR, exist_ok=True)

SOFFICE = r"C:\Program Files\LibreOffice\program\soffice.exe"
subprocess.run(
    [SOFFICE, "--headless", "--convert-to", "pdf", "--outdir", PREVIEW_DIR, PPTX],
    check=True
)

pdf_path = os.path.join(PREVIEW_DIR, "Distribucion_Exponencial_y_Pareto_UTP_2026.pdf")
doc = pymupdf.open(pdf_path)
for i, page in enumerate(doc, start=1):
    pix = page.get_pixmap(dpi=160)
    pix.save(os.path.join(PREVIEW_DIR, f"slide_{i:02d}.png"))
doc.close()
print(f"Rendered {i} dark-keynote slide previews into {PREVIEW_DIR}")
