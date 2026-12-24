"""Hypoport: older reports with revenue by segment and quarter. One request at a time (net.py)."""
import net
B = 'https://www.hypoport.de/wp-content/uploads/2015/10/'
for f in ['20131113_Praesentation_9M_2013_Hypoport_dt', '20140310_Praesentation_Geschaeftsjahr_2013', '20140505_Zwischenbericht_der_Hypopot_AG_zum_31._Maerz_2014_korr', '20140804_Praesentation_HypoportAG_H1_2014', '20141103_Praesentation_HypoportAG_Q3_2014__',
          '20150309_Hypoport-AG_GJ2014_Praesentation', '20150504_Zwischenbericht_der_Hypoport_AG_1.Quartal_2015']:
    s, _, b = net.fetch(B + f + '.pdf', net.DATA / 'hypo_report' / (f + '.pdf')); print(s, f, len(b or b''), flush=True)
    if s != 200: break
