"""render.py FILE PAGE OUT [SCALE]: one page of a saved PDF as a picture, for checking by eye"""
import sys, pdfplumber
with pdfplumber.open(sys.argv[1]) as d: d.pages[int(sys.argv[2]) - 1].to_image(resolution=int(sys.argv[4]) if len(sys.argv) > 4 else 90).save(sys.argv[3])
