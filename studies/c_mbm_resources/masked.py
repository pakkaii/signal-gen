"""masked.py FILE [from to]: text of a report with every number masked; years and dates written with a month are kept."""
import re, subprocess, sys
sys.stdout.reconfigure(encoding='utf-8')
def text(f): return subprocess.run(['pdftotext', '-layout', '-enc', 'UTF-8', str(f), '-'], capture_output=True).stdout.decode('utf8', 'replace')
M = r'January|February|March|April|May|June|July|August|September|October|November|December'
def mask(s):
    keep = {}
    def k(m): keep[len(keep)] = m[0]; return chr(0xE000 + len(keep) - 1)
    s = re.sub(rf'\b(\d{{1,2}}(st|nd|rd|th)?\s+)?({M})\s*,?\s*(20[012]\d)?|\b20[012]\d\b|\b[1-4](st|nd|rd|th)? ?(Q|quarter)|\bQ[1-4]\b|MFRS \d+', k, s)
    s = re.sub(r'\d[\d,.]*', '#', s)
    return re.sub('[\ue000-\uf8ff]', lambda m: keep[ord(m[0]) - 0xE000], s)
if __name__ == '__main__':
    L = [re.sub(r'\s{4,}', '    ', mask(l)) for l in text(sys.argv[1]).splitlines() if l.strip()]
    a, b = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, len(L)); print(len(L), 'lines'); print('\n'.join(L[a:b]))
