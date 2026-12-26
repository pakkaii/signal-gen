"""dates.py REGEX : lines of every document that match, digits masked except inside dates and unit/MW numbers."""
import re, subprocess, sys, glob
sys.stdout.reconfigure(encoding='utf-8')
M = r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*'
D = re.compile(rf"\d{{1,2}}(?:st|nd|rd|th)?\s+{M}\W*(?:20)?\d{{0,2}}|{M}\W*\d{{1,2}},?\s*20\d\d|{M}\W*(?:20)?\d\d|\d[\d,x]*\s?MW|Q\dFY\d\d|FY\d\d|Unit\W*\d", re.I)
def mask(l):
    keep = {}; 
    def f(m): keep[len(keep)] = m[0]; return f'\x01{chr(0x100+len(keep)-1)}\x01'
    l = D.sub(f, l); l = re.sub(r'\d', '#', l)
    return re.sub('\x01(.)\x01', lambda m: keep[ord(m[1])-0x100], l)
if __name__ == '__main__':
    for p in sorted(glob.glob('data/docs/'+(sys.argv[2] if len(sys.argv) > 2 else '*')+'.pdf')):
        t = subprocess.run(['pdftotext', '-layout', '-enc', 'UTF-8', p, '-'], capture_output=True).stdout.decode('utf8', 'replace')
        for l in t.splitlines():
            if re.search(sys.argv[1], l, re.I): print(p[10:-4], '|', re.sub(r'\s{2,}', '  ', mask(l.strip()))[:260])
