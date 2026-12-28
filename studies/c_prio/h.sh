#!/bin/bash
# turns saved PDFs into text (kept in data/)
for f in data/notes/*.pdf data/releases/*.pdf; do [ -e "$f" ] && [ ! -e "${f%.pdf}.txt" ] && pdftotext -enc UTF-8 -layout "$f" "${f%.pdf}.txt"; done; true
