"""Outside terms: ECB exchange rates and Eurostat's house price index (new dwellings, Poland). The Polish central bank's site
refused scripts on 24 December 2026, see frozen_amendment.json."""
import net
for u, d in [('https://data-api.ecb.europa.eu/service/data/EXR/D.USD+INR.EUR.SP00.A?startPeriod=2012-01-01&format=csvdata', 'ecb_inr_usd.csv'),
             ('https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/prc_hpi_q/Q.DW_NEW.I15_Q.PL?format=SDMX-CSV', 'hpi_pl_new.csv')]:
    s, h, b = net.fetch(u, net.DATA / d); print(u, s, len(b), b[:200])
