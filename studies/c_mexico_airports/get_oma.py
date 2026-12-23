"""OMA newsroom: list pages 1 to 18 (monthly passenger reports), one request every 10 s, stop at any refusal."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import net
for i in range(1, 21):
    s, h, b = net.fetch(f'https://news.oma.aero/news/?page={i}', net.DATA / f'oma_l{i}.html')
    if s != 200: sys.exit(f'{s} on page {i}: stop')
print('done')
