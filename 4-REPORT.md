# What 2,253 data analyst job postings actually ask for

Practice portfolio project on public data. The dataset is Kaggle's
["Data Analyst Jobs"](https://www.kaggle.com/datasets/andrewmvd/data-analyst-jobs):
2,253 US data analyst job postings scraped from Glassdoor, from 1,502 companies
across 19 states. Salary figures in the file are Glassdoor estimates, not pay
stated by the employer.

The question: if you are choosing what to learn next, or rewriting a CV for data
analyst roles, which skills actually appear in the postings, and which ones sit
with higher pay?

---

## 1. SQL and Excel appear in most postings

| Skill | Postings | Share |
|---|---|---|
| SQL | 1,363 | 60.5% |
| Excel | 903 | 40.1% |
| Statistics | 838 | 37.2% |
| Python | 633 | 28.1% |
| Stakeholders / communication | 618 | 27.4% |
| Tableau | 617 | 27.4% |
| Dashboards | 533 | 23.7% |
| Data visualization | 519 | 23.0% |
| R | 433 | 19.2% |
| SAS | 338 | 15.0% |

SQL appears in 60.5% of postings, Excel in 40.1%. Together they appear in 610
postings, 27% of the file. Neither is rare enough to be a differentiator on its
own, and neither looks optional.

638 postings (28.3%) never mention SQL. Those are mostly non-technical employers
(non-profits, health care, education) where the analyst works inside Excel and a
reporting tool.

Tableau is named 2.5 times as often as Power BI (617 vs 246 postings). That is a
fact about this sample of US postings, not a verdict on the two tools.

## 2. Most postings ask for a stack, not a skill

35% of postings (797) mention five or more of the 24 skills tracked here. Only
377 postings mention just one.

The most common pairs are SQL with statistics (616), Excel with SQL (610),
Python with SQL (547) and SQL with Tableau (515). Python almost never appears
without SQL in this data: of the 633 postings that mention Python, 547 also
mention SQL.

## 3. Salary estimates vary more by job level and state than by skill

Median estimated salary across the file is $68.5k. Group the postings by whether
they mention a given skill, and most of the gaps are small. The widest is SPSS,
14% below the median for postings that do not mention it:

| Skill | Median with | Median without | Difference |
|---|---|---|---|
| Looker | $73.0k | $68.5k | +6.6% |
| A/B testing | $72.5k | $69.0k | +5.1% |
| Python | $71.5k | $68.0k | +5.1% |
| AWS | $71.8k | $69.0k | +4.0% |
| SQL | $68.5k | $70.0k | -2.1% |
| Excel | $68.0k | $69.5k | -2.2% |
| Power BI | $65.2k | $69.0k | -5.4% |
| SPSS | $59.5k | $69.0k | -13.8% |

These are differences between groups of postings, not evidence that a skill
changes pay. A posting that names SPSS is a different posting from one that does
not; it is not the same job with one word added. What differs far more:

- **Title level.** Junior $62.0k, mid-level $68.5k, senior $73.0k. That is an
  18% gap in the median estimate from junior to senior.
- **State.** California $80.5k across 626 postings, Texas $61.2k across 394,
  Pennsylvania $59.5k across 114.

(The "Lead / Manager" group lands at $71.5k on 99 postings, below senior. Title
text alone is a blunt way to measure seniority, so treat that row as noise.)

## 4. What changes with level

Junior postings name Excel first (88 postings), ahead of statistics (70) and SQL
(69). Senior postings name SQL (277), statistics (194), Python (169) and Tableau
(163). The further up the title, the more the work is described as analysis and
tooling rather than spreadsheet upkeep.

## 5. Where the jobs are

Information Technology (570 postings, 25.3%) and Business Services (524, 23.3%)
are the two big sectors. Finance follows at 169. Half of the postings fall in the
$50k to $75k estimate band, 27% in $75k to $100k, and 11% above $100k.

Only 80 postings (3.6%) carry Glassdoor's Easy Apply flag, so almost every
application goes through the employer's own form or portal.

---

## Method

1. `fetch_data.py` downloads the CSV and checks it is 2,253 rows by 16 columns.
2. `build_db.py` cleans it: strips the rating out of the company name, parses
   `$37K-$66K (Glassdoor est.)` into a min, max and midpoint, maps the job title
   to a seniority level, takes the state out of the location string, and flags
   each of 24 skills with a keyword pattern applied to the description text.
3. `sql/queries.sql` holds 12 named queries, run against SQLite by `analyse.py`.
4. `analyse.py` also computes the medians (SQLite has no median function) and
   draws the five charts.

## Limitations, stated plainly

- **Keywords are a proxy.** A posting that says "SQL" in a list of nice-to-haves
  counts the same as one that requires it. The R pattern is guarded so "R&D" is
  not counted, but keyword counting still has edges.
- **Glassdoor estimates, not offers.** The salary column is Glassdoor's estimate
  for the posting, and 2,252 of 2,253 postings carry one. The values cluster
  tightly around the median, which is why the skill gaps come out small.
- **One point in time, one country.** These are US postings collected around
  2020. The mix will differ in Egypt or in 2026, and this file cannot speak to
  that.
- **Title parsing is rough.** "Data Analyst II" and "Associate Data Analyst"
  both land in buckets by keyword, not by what the employer meant.

## Next steps

- Split the salary comparison by state before comparing skills, since state
  moves pay more than any skill does here.
- Weight skills by whether they sit in a "required" sentence rather than
  anywhere in the description.
- Repeat the same analysis on Egyptian and Gulf postings, where the Power BI and
  Tableau balance is likely to look different.
