"""The two 2011 reports: columns are quarter, same quarter a year ago, quarter before, year to date, year to date a year ago.
Writes tonnes_2011.csv (typed from the printed rows of the June and December 2011 reports; checked by the year to date)."""
import csv, pathlib
H = pathlib.Path(__file__).resolve().parent
# June 2011 report: (sold year to date 2011, produced year to date 2011)
J = {("Century", "zinc"): (198443, 241261), ("Century", "lead"): (9295, 13651), ("Century", "silver"): (40051, 0),
     ("Golden Grove", "zinc"): (26271, 29463), ("Golden Grove", "copper"): (10377, 9829), ("Golden Grove", "gold"): (1764, 0),
     ("Golden Grove", "silver"): (103473, 0), ("Rosebery", "zinc"): (36552, 36889), ("Rosebery", "lead"): (12326, 10391),
     ("Rosebery", "copper"): (0, 899), ("Rosebery", "gold"): (7304, 0), ("Rosebery", "silver"): (671769, 0),
     ("Sepon", "copper"): (37850, 36822), ("Sepon", "gold"): (40824, 0)}
# December 2011 report: sold in the December quarter, September quarter, year 2011
D = {("Century", "zinc"): (123036, 97770, 419249), ("Century", "lead"): (5433, 10288, 25112), ("Century", "silver"): (23823, 72995, 123895),
     ("Golden Grove", "zinc"): (20991, 12699, 59961), ("Golden Grove", "copper"): (8231, 8033, 26641), ("Golden Grove", "gold"): (13927, 1743, 17434),
     ("Golden Grove", "silver"): (779132, 123484, 1006089), ("Golden Grove", "lead"): (3380, 0, 3380), ("Rosebery", "zinc"): (16166, 18188, 70723),
     ("Rosebery", "lead"): (3785, 6957, 23068), ("Rosebery", "copper"): (0, 983, 983), ("Rosebery", "gold"): (4716, 12837, 24856),
     ("Rosebery", "silver"): (209803, 839028, 1710835), ("Sepon", "copper"): (19944, 21714, 79509), ("Sepon", "gold"): (11894, 18410, 71129)}
MADE = {("Century", "zinc"): (133974, 122015, 497251), ("Golden Grove", "zinc"): (12610, 28614, 70687),       # produced: December, September, year
        ("Golden Grove", "copper"): (7341, 4490, 21661), ("Rosebery", "zinc"): (22298, 21484, 80670), ("Sepon", "copper"): (20860, 21178, 78859)}
out = [["2011H1", "2011H1", *k, *v] for k, v in J.items()]
for k, (a, b, y) in D.items():
    p = MADE.get(k, (0, 0, 0)); out += [["2011H2", "2011H2", *k, a + b, p[0] + p[1]], ["2011H2", "2011H1", *k, y - a - b, p[2] - p[0] - p[1]]]
    if k in J and abs(J[k][0] - (y - a - b)) > .02 * max(1, J[k][0]): print("first half differs between the two reports", k, J[k][0], y - a - b)
with open(H / "tonnes_2011.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["report", "half", "mine", "metal", "sold", "produced"]); w.writerows(out)
