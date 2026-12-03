# San Antonio Book Festival 2026: Attendee Spending Survey

How much do attendees of the free San Antonio Book Festival spend because of it, and who spends the most? I designed an attendee survey, collected 314 responses in person at the April 11, 2026 festival, and analyzed what they spent and why.

## Results

- **Each attendee spent about $70 because of the festival** (95% CI: $57 to $83). That includes only the spending respondents attributed to the festival. The median was $45, since a few large spenders pull the average up.
- **Most of that money stayed at the festival:** shopping accounted for 46% of direct spending and food for 25%. Lodging was only 7%, because just 5% of respondents stayed overnight.
- **The festival brings people downtown.** 89% said it influenced their decision to visit downtown San Antonio that day.
- **For context on scale:** every 1,000 attendees means about **$70,000 in direct spending** ($57,000 to $83,000). The survey didn't count total attendance, so these results are reported per attendee rather than as a festival-wide total.

![Spending by residence](outputs/figures/spending_by_residence.png)

## Who spends the most

**Visitors from outside Bexar County spent about 2.5 times as much per person as locals.** The median was $102 against $40, a gap that is clearly significant (p < .001). They spent more in every category, and lodging was almost entirely theirs. They were only 12% of respondents (39 people). One out-of-county visitor reported $1,688 per person, and without that response the out-of-county average falls from $171 to $131. That's still more than twice the local average.

**Solo visitors spent the most per person, and spending fell as party size grew.** Among Bexar County residents, median food and shopping spending was $50 for people attending alone, $35 for pairs, $27 for groups of 3, and $16 for groups of 4 (p = .015). Larger groups likely share purchases and include children.

![Spending by party size](outputs/figures/spending_by_party_size.png)

**Differences that look meaningful but aren't statistically reliable** (among Bexar residents, food and shopping):

| Comparison | What the data shows | p-value |
|---|---|---|
| Gender | Women $33 median vs. men $26 | .28 |
| Repeat visits | First-timers $27 median vs. 3-5 prior visits $43 | .31 across all groups |
| Age | Highest for 35-44 and 55-64, lowest under 21 and 65+ | .06 |

With 55 men and only 11 people who had visited 6 or more times, the sample is too small to tell these differences apart from chance.

**How people heard about the festival:** social media 47%, word of mouth 25%, previous attendance 24%, library 12%, paid advertising 9%. Respondents could choose more than one.

## Survey design

The full questionnaire is in [docs/survey.md](docs/survey.md). The key choices:

- **Attribution questions.** Respondents said whether their spending was a direct result of the festival. If it wasn't, they gave the share that was, from 0% to 95%. Only that share counts. Without this step, someone who was downtown anyway and stopped by would count in full, overstating the festival's impact. 71% said their spending was fully because of the festival.
- **Party-level spending.** Respondents estimated what their whole party spent in each category (food, shopping, transportation, entertainment, lodging). Shared purchases are easier to estimate for a group, so the totals were divided by party size to get per-person figures.
- **Residence and overnight stays.** These separate spending that comes into the local economy from outside it.

**Who responded:** 88% lived in Bexar County, 55% were first-time attendees, 80% were women, and the largest age group was 21-34 (35%).

## Building on the original course project

The original project, for a marketing course, focused on survey design and data collection: writing the questionnaire, surveying attendees at the festival, and presenting descriptive results ([report](docs/original_report.pdf), [slides](docs/original_slides.pdf)). Statistical testing was outside its scope. Rebuilding the analysis in Python reproduced the original figures to within a few cents, and this version adds the statistical layer:

1. **Significance tests for every segment comparison.** They confirm the residence and party-size differences, and show that the gender, repeat-visit, and age gaps are too small to separate from chance with this sample. That changes which recommendations the data supports: out-of-town packages and solo-friendly programming are backed by the results, while loyalty and male-audience initiatives are worth testing but not yet supported.
2. **Medians alongside averages.** With one respondent at $1,688 per person, the median ($45) is a better picture of a typical attendee than the average ($70). The average is still the right figure for totals.
3. **A confidence interval for average spending** ($57 to $83), in place of a test of whether spending was above zero.
4. **A methods section,** covering the sample size, how responses were collected, and how attribution worked.
5. **Clearer labels,** for example noting that the segment comparisons use Bexar County residents only.

## Limitations

- **Convenience sample.** Respondents were attendees who agreed to take the survey, so they may not represent everyone who came.
- **Spending is self-reported,** and some of it was estimated during the festival day.
- **Direct spending only.** It doesn't estimate ripple effects, like vendors spending their revenue elsewhere in the city.
- **Small out-of-county group.** With 39 respondents, the visitor estimates are less precise than the local ones.

## Data and privacy

The survey responses include zip codes and open-text answers, so the raw file is not in this repository. A [synthetic file](data/synthetic/bookfest_synthetic.csv) with the same columns lets the code run, but every column is sampled independently, so results on it won't match the numbers above. Everything in `outputs/` is aggregated.

## How to run

```bash
pip install -r requirements.txt
python src/analyze.py       # tables in outputs/
python src/make_charts.py   # charts in outputs/figures/
```

With the real survey file at `data/raw/bookfest_2026_survey.sav`, results go to `outputs/`. Without it, the scripts use the synthetic file and write to `outputs/synthetic_run/`.

## Repository structure

```
data/
  raw/          real survey file goes here (never committed)
  synthetic/    bookfest_synthetic.csv, a stand-in with no real responses
docs/
  survey.md             the questionnaire and design choices
  original_report.pdf   original course report
  original_slides.pdf   original presentation
src/
  load.py             reads the survey and rebuilds per-person direct spending
  analyze.py          profile, spending, segment comparisons with significance tests
  make_charts.py      README charts
  make_synthetic.py   how the synthetic file was made
outputs/        aggregate tables and charts
```

---

Luke Morris | Business Analytics, Trinity University
