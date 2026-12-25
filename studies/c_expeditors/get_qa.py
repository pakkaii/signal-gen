"""Expeditors' own published answers to investor questions (investor.expeditors.com: no robots file; terms: copyright only). Read for company numbers about the coming quarter."""
import net
B = 'https://investor.expeditors.com/~/media/Files/E/Expeditors-IR-V2/8k-files/'
for n in ('expd-qa-form-8k-filed-5-20-22', '2022-8-31-q-and-a-form-8-k-filing', '2023%20EXPD%20QA%20form%208K%20filed%2082423', 'expd-q4-23-q-n-a-8-k-filing-3-5-24', '2025-1-13-qa-form-8-k-filing', '2025-5-14-qa-form-8-k-filing',
          'expd-q325-q-a-8-k-filing-11-14-25', 'expd-q425-q-a-8-k-filing-3-23-26', 'expd-q126-q-a-8-k-filing-5-20-26', 'expd-q226-q-a-filing-8-11-26'):
    print(n, net.fetch(B + n + '.pdf', net.DATA / f'qa/{n.replace("%20", "-")}.pdf')[0], flush=True)
