"""PSO's own furnace-oil price notices (psopk.com HSFO archive, pages 1 to 12, newest first)."""
import net
net.DEFAULT_GAP = 12
for n in range(1, 13):
    s, h, b = net.fetch(f'https://psopk.com/fuel-prices/hsfo/archives?page={n}', net.DATA / f'arch/hsfo_{n}.html'); print(n, s, len(b), flush=True)
    if s in (401, 403, 418, 429): break
