"""Orsted's British offshore wind farms and their Elexon balancing-mechanism units (from Elexon's reference list, data/bmunits_all.json).
Every unit of each farm is listed; Hornsea 3 takes every unit whose code starts T_HOWCO (it entered in stages)."""
FARMS = {'Barrow': ['T_BOWLW-1'], 'Burbo Bank': ['E_BURBO'], 'Burbo Bank Extension': ['T_BRBEO-1'], 'Gunfleet Sands 1': ['T_GNFSW-1'],
         'Gunfleet Sands 2': ['T_GNFSW-2'], 'Hornsea 1': ['T_HOWAO-1', 'T_HOWAO-2', 'T_HOWAO-3'], 'Hornsea 2': ['T_HOWBO-1', 'T_HOWBO-2', 'T_HOWBO-3'],
         'Hornsea 3': [f'T_HOWCO-{i}' for i in range(1, 9)], 'Lincs': ['T_LNCSW-1', 'T_LNCSW-2'],
         'London Array': ['T_LARYW-1', 'T_LARYW-2', 'T_LARYW-3', 'T_LARYW-4'], 'Race Bank': ['T_RCBKO-1', 'T_RCBKO-2'],
         'Walney 1': ['T_WLNYW-1'], 'Walney 2': ['T_WLNYO-2'], 'Walney Extension': ['T_WLNYO-3', 'T_WLNYO-4'],
         'West of Duddon Sands': ['T_WDNSO-1', 'T_WDNSO-2'], 'Westermost Rough': ['T_WTMSO-1']}
UNIT_FARM = {u: f for f, us in FARMS.items() for u in us}
