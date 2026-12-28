# Find the masthead

A booking for Patna. The right date. The right ad code. Look again at [sheet 22](https://tianchuan2017.github.io/print-check/?sheet=22). The office has filed the same order twice.

[Review the cases](https://tianchuan2017.github.io/print-check/) · [80-second video](https://tianchuan2017.github.io/print-check/demo.mp4) · [Two-page write-up](report.pdf) · [Results](runs.csv) · [Final workflow](masthead.json)

## Run a file in Patram 1.5

1. Download [the project](https://github.com/tianchuan2017/print-check/archive/refs/heads/main.zip) and unpack it. In the [BharatGen Playground builder](https://playground.bharatgen.com/vision/studio/build), use **Import…** to load `masthead.json`.
2. Open **Order with press cutting**, then upload `checks/22.pdf`. Choose **Run it live** and open **All results**. The missing newspaper name should trigger human review. The workflow uses one stage, shown as five credits per page during testing.
3. Import `proof.json` and try 22 again. Both halves agree and the original check lets it through. Try 19 for a clean page, 07 for an edition mismatch and 27 for a matching invoice. For a new test, put the order and its clipping on one page. Each should show an ad code, city and date.

I used the Playground for every decision. The [viewer](https://tianchuan2017.github.io/print-check/) replays the exports. To score them offline, run `python3 score.py` with Python 3.9 or newer. It checks the labels, the 30 PDF hashes, the order codes and the rule IDs, prints the scores and writes `runs.csv`. No key or external packages are required. To run the viewer locally use `python3 -m http.server 8000 --bind 127.0.0.1` in this directory.

## What changed

Patram extracts the order and clipping separately in a single pass. Six presence checks and three pairwise comparisons formed my first workflow. Adding one more field and asking for a review when the masthead is missing caught four bad files. Each check flagged by the Playground goes to a human. A match still needs an editor to check the publication, advertiser, size, wording and placement against the full page.

| Test cases | Original correct | Revised correct |
| --- | ---: | ---: |
| 01–18, simple examples | 18/18 | 18/18 |
| 19–24, simulated photos | 5/6 | 6/6 |
| 25–30, unseen layout | 3/6 | 6/6 |
| All | 26/30 | 30/30 |

* The labels in [expected.csv](expected.csv), [challenge.csv](challenge.csv) and [unseen.csv](unseen.csv) were written before running each batch. The first 18 predate the repository. Commit `0db9326` records the second set before those runs. Commit `c1123f6` freezes both workflows and the last six labels. I designed these last six to stress the failure seen on 22. I kept both workflows unchanged during that test.
* [results](results) and [checked](checked) contain the original and revised JSON responses respectively. Each was run once per sheet. On sheets 25–30 the revised workflow ran first. [Timings](timings.csv) came from the Playground timing panel. The median was 1.6 seconds in both groups of 30. The optional instructions for editors in the final workflow were shortened for clarity. Its extraction and checks match the export.
* The original missed 22, 26, 27 and 29. Both versions passed all 11 clean sheets. On 20 the clipping says Nashik and the order says Pune. Patram left the second city blank. On 16 it returned a blur tag for a code and counted that as present. Both sheets still went to review. The score measures routing decisions.
* All documents, mastheads and ads are synthetic, in English, from three layouts. See the [Central Bureau of Communication manual, p. 3](https://cbcindia.gov.in/cbc/public/uploads/website_advisory/1727786797-1343-advisoryFile.pdf#page=3) for an example of why an ad desk needs to see the full page and a close-up. This independent desk check leaves the original evidence with the editor.

Chuan Tian · Patram Innovision Hackathon · Track 1. AI assistance covered workflow design, examples, execution, code, video and writing. The MIT license covers the original code and examples. BharatGen retains its rights to its services and formats.

## Next test

How much of the newspaper title has to be visible before the check lets a clipping through? I'm seeking compute from [Modelsell](https://modelsell.com/) to test progressively cropped copies of the same page across vision models.
