# Data analyst job market: what 2,253 US postings ask for

A SQL and Python analysis of Kaggle's "Data Analyst Jobs" dataset: which skills
US data analyst postings actually name, which ones sit with higher estimated
pay, and how much of the pay gap is really about skill rather than level and
location.

Practice portfolio project on public data. See [REPORT.md](REPORT.md) for the
findings and the numbers behind them.

![Skill demand](charts/01_skill_demand.png)

## What the data is

2,253 US data analyst job postings scraped from Glassdoor, from 1,502 companies
across 19 states. Salary figures are Glassdoor estimates attached to each
posting, not employer-stated pay. Source:
[kaggle.com/datasets/andrewmvd/data-analyst-jobs](https://www.kaggle.com/datasets/andrewmvd/data-analyst-jobs),
published by Larxel (andrewmvd) from an original scrape by picklesueat.

## Headline numbers

- **SQL appears in 60.5% of postings, Excel in 40.1%.**
- **35% of postings ask for five or more of the 24 tracked skills.** Only 17%
  ask for one.
- **Salary estimates differ far more by job level and state than by skill.**
  Most skills sit within a few points of the median estimate, and the widest gap
  is SPSS postings at about 14% below it. Junior postings carry a median of
  $62.0k against $73.0k for senior, and California $80.5k against Pennsylvania
  $59.5k. These are differences between groups of postings, not estimates of
  what a skill pays.
- **Python usually appears alongside SQL:** 547 of the 633 postings that mention
  Python also mention SQL.

| Chart | File |
|---|---|
| Skill demand | `charts/01_skill_demand.png` |
| Salary by skill | `charts/02_salary_by_skill.png` |
| Salary by title level | `charts/03_salary_by_seniority.png` |
| Postings and pay by state | `charts/04_states.png` |
| Skill co-occurrence | `charts/05_skill_pairs.png` |

## How to run it

```bash
pip install -r requirements.txt
python fetch_data.py     # uses data/raw/DataAnalyst.csv, or the Kaggle API if credentials are set
python build_db.py       # cleans it and loads data/analyst_jobs.db (SQLite)
python analyse.py        # runs sql/queries.sql, writes outputs/csv and charts
```

Python 3.10+, pandas, matplotlib.

## Files

```
fetch_data.py          download + shape check
build_db.py            cleaning, salary parsing, seniority mapping, skill flags
sql/queries.sql        12 named queries (demand, pairs, seniority, sectors, ...)
analyse.py             runs the queries, computes medians, draws the charts
outputs/csv/           one CSV per query, plus the salary tables
charts/                the five charts used in the report
REPORT.md              findings, method and limitations
```

## Method notes

- Salary strings like `$37K-$66K (Glassdoor est.)` are parsed into a min, max
  and midpoint. The midpoint is what the salary tables use.
- Skills are counted with keyword patterns over the job description text. The
  pattern for R is guarded so "R&D" is not counted, but keyword counting is a
  proxy, not a requirement parser.
- Seniority comes from the job title text, which is rough at the edges.

## Data, licence and attribution

- **Source:** [Data Analyst Jobs](https://www.kaggle.com/datasets/andrewmvd/data-analyst-jobs)
on Kaggle, published by Larxel (andrewmvd), built on an original scrape by
picklesueat. The job descriptions and company names in it belong to the
employers who wrote them.
- **Licence:** Kaggle reports none for this dataset ("License was not specified
at the source"). Because there is no stated licence to rely on, the raw CSV is
**not** redistributed in this repository.
- **What is here instead:** aggregate output only. Counts, medians, shares and
charts are summary statistics calculated from the data, not a copy of it.
- **How to get the data:** download the CSV from the Kaggle page with your own
account and save it as `data/raw/DataAnalyst.csv`, or set `KAGGLE_USERNAME` and
`KAGGLE_KEY` and let `fetch_data.py` pull it through the Kaggle API.
- `fetch_data.py` uses those two routes only. It has no mirror fallback, so the
only source this project points at is Kaggle.

## Limitations

US postings only, collected around 2020, with Glassdoor salary estimates. The
findings describe this file. They are not a claim about the market today or
about Egypt and the Gulf.
