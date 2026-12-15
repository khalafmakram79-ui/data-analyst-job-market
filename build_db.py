"""Clean the raw postings and load them into SQLite.

Run fetch_data.py first.

Output
  data/analyst_jobs.db
    jobs    one row per posting, with parsed salary, seniority, state and company fields
    skills  one row per posting x skill mentioned in the job description
"""
import re
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw" / "DataAnalyst.csv"
DB = ROOT / "data" / "analyst_jobs.db"

# Keyword patterns applied to the lowercased job description.
# R uses a guarded pattern so "R&D" and words containing r are not counted.
SKILLS = {
    "SQL": r"\bsql\b",
    "Excel": r"\bexcel\b",
    "Python": r"\bpython\b",
    "Tableau": r"\btableau\b",
    "Power BI": r"\bpower\s?bi\b",
    "R": r"(?<![a-z0-9])r(?![a-z0-9&])",
    "SAS": r"\bsas\b",
    "SPSS": r"\bspss\b",
    "Looker": r"\blooker\b",
    "AWS": r"\baws\b|amazon web services",
    "Azure": r"\bazure\b",
    "Google Cloud": r"\bgoogle cloud\b|\bgcp\b",
    "Snowflake": r"\bsnowflake\b",
    "Redshift": r"\bredshift\b",
    "BigQuery": r"\bbigquery\b",
    "ETL": r"\betl\b",
    "Statistics": r"\bstatistic",
    "A/B testing": r"a/?b test|\bab test",
    "Data visualization": r"visuali[sz]ation",
    "Dashboards": r"\bdashboard",
    "Machine learning": r"machine learning",
    "VBA": r"\bvba\b",
    "Alteryx": r"\balteryx\b",
    "Stakeholders": r"stakeholder",
}

# Checked in order; first match wins.
SENIORITY = [
    ("Intern", r"\bintern\b"),
    ("Lead / Manager", r"\blead\b|\bprincipal\b|\bstaff\b|\bhead\b|\bdirector\b|\bmanager\b|\bmgr\b"),
    ("Senior", r"\bsenior\b|\bsr\.?\b"),
    ("Junior", r"\bjunior\b|\bjr\.?\b|\bentry\b|\bassociate\b|\bi\b"),
]


def parse_salary(value: str):
    """'$37K-$66K (Glassdoor est.)' -> (37, 66, 51.5); '-1' -> (None, None, None)."""
    nums = re.findall(r"\$?\s*(\d{2,3})\s*K", str(value))
    if len(nums) >= 2:
        lo, hi = float(nums[0]), float(nums[1])
        if lo > 0 and hi >= lo:
            return lo, hi, round((lo + hi) / 2, 1)
    return None, None, None


def seniority(title: str) -> str:
    t = str(title).lower()
    for label, pattern in SENIORITY:
        if re.search(pattern, t):
            return label
    return "Mid-level"


def state(location: str) -> str:
    loc = str(location).strip()
    if "," in loc:
        code = loc.rsplit(",", 1)[-1].strip()
        if re.fullmatch(r"[A-Z]{2}", code):
            return code
    return "Unknown"


def main() -> None:
    raw = pd.read_csv(RAW)

    jobs = pd.DataFrame(
        {
            "job_id": range(1, len(raw) + 1),
            "job_title": raw["Job Title"].str.strip(),
            "company": raw["Company Name"].astype(str).str.split("\n").str[0].str.strip(),
            "location": raw["Location"].astype(str).str.strip(),
            "state": raw["Location"].map(state),
            "headquarters": raw["Headquarters"].astype(str).str.strip(),
            "sector": raw["Sector"].replace("-1", "Not disclosed"),
            "industry": raw["Industry"].replace("-1", "Not disclosed"),
            "company_size": raw["Size"].replace("-1", "Unknown"),
            "ownership": raw["Type of ownership"].replace("-1", "Unknown"),
            "revenue": raw["Revenue"].replace("-1", "Unknown"),
            "rating": raw["Rating"].replace(-1, pd.NA),
            "founded": raw["Founded"].replace(-1, pd.NA),
            "easy_apply": (raw["Easy Apply"].astype(str) == "True").astype(int),
            "description": raw["Job Description"].astype(str),
        }
    )

    parsed = raw["Salary Estimate"].map(parse_salary)
    jobs["salary_min_k"] = [p[0] for p in parsed]
    jobs["salary_max_k"] = [p[1] for p in parsed]
    jobs["salary_mid_k"] = [p[2] for p in parsed]
    jobs["has_salary"] = jobs["salary_mid_k"].notna().astype(int)
    jobs["seniority"] = jobs["job_title"].map(seniority)
    jobs["company_age"] = 2020 - pd.to_numeric(jobs["founded"], errors="coerce")

    text = jobs["description"].str.lower()
    rows = []
    for skill, pattern in SKILLS.items():
        hit = text.str.contains(pattern, regex=True, na=False)
        rows.extend({"job_id": jid, "skill": skill} for jid in jobs.loc[hit, "job_id"])
    skills = pd.DataFrame(rows, columns=["job_id", "skill"])

    DB.parent.mkdir(parents=True, exist_ok=True)
    if DB.exists():
        DB.unlink()
    con = sqlite3.connect(DB)
    jobs.drop(columns=["description"]).to_sql("jobs", con, index=False)
    skills.to_sql("skills", con, index=False)
    con.execute("CREATE INDEX idx_skills_job ON skills(job_id)")
    con.execute("CREATE INDEX idx_skills_skill ON skills(skill)")
    con.commit()
    con.close()

    print(f"jobs:   {len(jobs):,} rows")
    print(f"skills: {len(skills):,} rows across {skills['skill'].nunique()} skills")
    print(f"postings with a Glassdoor salary estimate: {jobs['has_salary'].sum():,}")
    print(f"database -> {DB}")


if __name__ == "__main__":
    main()
