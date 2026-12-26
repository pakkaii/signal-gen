"""Saves the company's own notices that date each purchase or unit start (links found on its stock-exchange-releases page)."""
import re, sys, net
t = (net.DATA/'site/exch.html').read_text(encoding='utf8')
for k in ['LettetobsenseMCCPLacquisition-130626', 'Lettertobsensetidong-150626', 'Kutehrcommissioning', 'Kutehr-2nd-unit-commissioning', 'Kutehr-Unit-3-commissioning', 'IBEULcommissioningsigned-160124',
          'Letter-to-BSE-NSE-JSWEUL-Unit-2-150125', 'Completion-acquisition-KSK-Mahanadi-Power-Company-Limited', 'LetterofAcqofIBEULFinalSigned']:
    u = re.search(r'"([^"]*'+re.escape(k)+r'\.pdf)"', t)[1]
    if 'jswin.s3' in u: print(k, 'file store, skipped', u); continue
    s, h, b = net.fetch(u, net.DATA/'notices'/f'{k}.pdf'); print(k, s, len(b), flush=True)
    if s != 200: sys.exit('stopped')
