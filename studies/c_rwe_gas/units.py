"""RWE's British combined-cycle gas units in Elexon's unit list (reference list of 19 December 2026, lead party RWE Generation UK plc).
King's Lynn (KLYN) was bought from Centrica during the first quarter of 2020; it is counted from the first day of the month fixed in frozen_choices.json."""
CORE = ['T_PEMB-11', 'T_PEMB-21', 'T_PEMB-31', 'T_PEMB-41', 'T_PEMB-51', 'T_STAY-1', 'T_STAY-2', 'T_STAY-3', 'T_STAY-4',
        'T_DIDCB5', 'T_DIDCB6', 'T_LBAR-1', 'E_GYAR-1']
LYNN = 'E_KLYN-A-1'
UNITS = CORE + [LYNN]
PLANT = {**{u: 'Pembroke' for u in CORE[:5]}, **{u: 'Staythorpe' for u in CORE[5:9]}, 'T_DIDCB5': 'Didcot B', 'T_DIDCB6': 'Didcot B',
         'T_LBAR-1': 'Little Barford', 'E_GYAR-1': 'Great Yarmouth', LYNN: "King's Lynn"}
