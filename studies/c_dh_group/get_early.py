"""Papers published between a notice and its report that might hold interim revenue; saved to data/early/ and searched for revenue lines."""
import csv, io, re, subprocess, zipfile, net
W = ['2025.11.28. - Közgyűlési előterjesztések', '2025.11.28. - Közgyűlési Mellékletek', '2026.12.01. Közgyűlési előterjesztések - Rendkívüli Közgyűlés', '2026.12.01. Közgyűlési előterjesztések - Rendkívüli Közgyűlés - Mellékletek', '2024 - Befektetői prezentáció', 'Olasz leányvállalat Credipass S.r.l. sajtóközleménye']
for r in csv.DictReader(open('documents.csv', encoding='utf-8')):
    if r['name'].strip() not in W: continue
    f = net.DATA / 'early' / (r['date'] + '_' + r['file'][:6] + '.bin'); s, h, b = net.fetch('https://api.dh.group/api/getFile/' + r['file'], f); parts = [('', b)]
    if b[:2] == b'PK':
        z = zipfile.ZipFile(io.BytesIO(b)); parts = [(n, z.read(n)) for n in z.namelist()]
    print('\n##', r['date'], r['name'], s, len(b), [(n[:60], x[:4]) for n, x in parts])
    for n, x in parts:
        if x[:4] != b'%PDF': continue
        (net.DATA / 'early' / 'part.pdf').write_bytes(x); t = subprocess.run(['pdftotext', '-layout', '-enc', 'UTF-8', str(net.DATA / 'early' / 'part.pdf'), '-'], capture_output=True).stdout.decode('utf-8', 'replace')
        hit = [re.sub(' {3,}', '  ', l)[:200] for l in t.splitlines() if re.search(r'árbevétel|közbenső|I+\. negyedév|harmadik negyedév|szeptember 30|Q1|Q3', l, re.I)]; print('  ', n[:50], len(t), 'chars'); print('\n'.join('     ' + l for l in hit[:25]))
