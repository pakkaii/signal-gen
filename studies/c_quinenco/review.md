# Independent review: Quiñenco (Enex)

## Verdict

**I agree: skip.** I rebuilt the score with my own code before opening the tester's scorer. Every main number came out the same.

| | Tester | Review |
|---|---|---|
| Quarters counted | 32 | 32 |
| Our formula's average miss | 5.04% | 5.04% |
| Hardest simple rule (last quarter × price change) | 3.98% | 3.98% |
| Ours closer | 15 of 32 | 15 of 32 |
| Ours closer, last eight | 7 | 7 |

The bar needs 70% won and a smaller miss, or a miss at least 10% smaller with half won. Ours is about 27% larger, with under half won.

## Was the order right?

Yes, as far as the local record shows.

- The rules, scorer and price table were committed at 14:49:05 on 26 December 2026. The first release covering a counted quarter was requested later. The log is consistent with this.
- The inputs were committed at 15:04, and the first score at 15:08.
- The rules, the scorer and out_first.txt have one commit each. Running the scorer again gives the same text.
- The figures seen early are listed in the rules. Without them the verdict is still skip.

## Are the reported figures right?

Yes.

- I searched the text of all 40 saved releases. Each holds both its sales figure and its year-ago figure. I read the sentence or table row for most of them, including the three largest misses: October to December 2016 (15%), April to June 2026 (12%) and October to December 2015 (12%).
- **October to December 2017:** the 2017 accounts give 1,888,725 million pesos. Less the three printed quarters, that is 513,523. The release a year later prints 513,523.
- For nine full years, the four quarters add up to the full-year figure printed in the releases or accounts, within 2 million pesos.
- **Restated year-ago figures:** none, in the 33 rows where the first printing is also held. The other eight cannot be checked. The formula takes growth from one release, so this does no harm.
- I checked two Copec litre rows on the page (October to December 2018, April to June 2026) and one in the text (July to September 2015). They match.

**One gap in the proof.** The accounts behind the 2017 figure were approved on 29 March 2018, but the site's copy was saved on 13 April. The next forecast is dated 10 April. The results notice of 29 March gives litres, not sales. Without the four quarters that use this figure, the misses are 5.3% and 4.1%: still skip.

## Are the prices right?

Yes.

- I read the commission's workbook directly. My quarterly averages match prices.csv to the cent. No week is missing since July 2013.
- Units do not change. The 61% jump in diesel in the week of 30 March 2026 is real: refinery prices rose too, and Quiñenco's release names the Strait of Hormuz crisis.
- Sales tax (VAT) is a constant 19%, so it drops out of every ratio.
- Splitting weeks between quarters by day changes our miss from 5.0% to 5.1%.
- Old posting dates cannot be proven. The tester says so. Leaving out up to four weeks changes little.

## Did the simple rules get every free step?

Yes. Two of them use the same price, and the hardest is one of those. I also tried half of each price-adjusted rule: its miss is 4.4%, so it is not harder. Guidance is scored only if it exists, and none was found.

## Could one change turn the verdict?

No. None of these gives anything better than skip:

- petrol weights from 0% to 100%, in steps of 10 points;
- dropping any one quarter, or any one year;
- growth averaged over two quarters, or a base of the last four quarters' litres;
- passing on 60% to 120% of the price change;
- leaving out quarters touched by purchases;
- the three side versions.

The years 2024 to 2026 look better, but that is 11 quarters against a minimum of 12, picked after the score. Against the hardest rule of those years, ours was closer in 6 of 11, not 9.

## Was the file index allowed?

**Yes, by the wording of the robots file.**

- The year selector posts to /wp-admin/admin-ajax.php. The file bars /wp-admin/, so leaving it alone was right.
- The index is at /wp-json/wp/v2/media. No line bars /wp-json/, and the file opens with "Allow: /". The index answered without a login.
- The releases are in /wp-content/uploads/, which the file both bars and allows with lines of equal length. The usual reading of such a tie is that the allowance wins.
- The file asks for 10 seconds between requests. The shortest gap in the log is 11.

Two cautions. First, the index gave the tester the same list the barred selector gives. That is a different, open door, not a way through the barred one, but the owner should know. Second, one request (06:34:52) used the index's search option. The file bars searches written `?s=`. This one was written `search=` after another option, so the line does not cover it, though it is close to the intent. It gave a server error and was not repeated.

## Do the claims in results.md follow?

Yes, with these changes, each marked in the text:

1. The usual lead is 52.5 days (the middle value), not "about 56".
2. The 9 wins of 11 since 2024 were not against the hardest rule of those years.
3. The timing gap for the 2017 figure is stated.
4. "No restatements" holds for the 33 rows that can be checked.
5. The access note now says which address was barred and which was not.

The frozen rules also name a check that includes 2020 to 2023 "if those releases are read". The releases for 2020 to 2022 were not read, so that line of the score repeats the main result.

## Private details and publisher tables

None found in committed files. Documents and the commission's weekly table stay in data/, which git ignores. The committed tables hold company figures and our own quarterly price averages.

## Files

review.py is my code; out_review.txt is its output. The last block of tests was added after I read score.py and results.md. No web requests were made for this review.
