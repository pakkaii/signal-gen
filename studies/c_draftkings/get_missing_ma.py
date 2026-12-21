"""The five 2023 Massachusetts own-month reports that get_data.py's file-name filter skipped (found by the review): February, March, April,
May and December 2023, listed on the revenue report archive page. One request at a time, 10 s apart; stops at any refusal."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import net
for n in ('February-Rev-Report.pdf', 'March-Rev-Report.pdf', 'April-Rev-Report-Final.pdf', 'May-Rev-Report-Final-Version.pdf', 'December-Revenue-Report-Final.pdf'):
    s, h, b = net.fetch('https://massgaming.com/wp-content/uploads/' + n, net.DATA/'ma'/('2023_' + n))
    print(s, len(b), n, next((v for k, v in h.items() if k.lower() == 'last-modified'), ''), flush=True)
    if s in (401, 403, 429): sys.exit('refused')
