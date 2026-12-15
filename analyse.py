"""Run the SQL analysis and build the charts.

Run build_db.py first.

Outputs
  outputs/csv/*.csv   one table per query, plus the salary tables
  charts/*.png        five charts used in the report
"""
import re
import sqlite3
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent
DB = ROOT / "data" / "analyst_jobs.db"
SQL_FILE = ROOT / "sql" / "queries.sql"
CSV_DIR = ROOT / "outputs" / "csv"
CHART_DIR = ROOT / "charts"

INK = "#1f2d3d"
ACCENT = "#2e7d8f"
ACCENT_2 = "#e08a3c"
GRID = "#dfe3e8"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "axes.edgecolor": GRID,
        "axes.labelcolor": INK,
        "text.color": INK,
        "xtick.color": INK,
        "ytick.color": INK,
        "axes.titlesize": 13,
        "axes.labelsize": 10,
        "figure.dpi": 160,
    }
)


def load_blocks(path: Path):
    """Split queries.sql into (name, sql) pairs."""
    text = path.read_text()
    blocks = re.split(r"^-- name: ", text, flags=re.M)[1:]
    out = []
    for block in blocks:
        name = block.splitlines()[0].strip()
        body = "\n".join(
            line for line in block.splitlines()[1:] if not line.strip().startswith("--")
        ).strip()
        out.append((name, body))
    return out


def tidy(ax, title, subtitle=None):
    """Left-aligned title with an optional subtitle line above the axes."""
    ax.set_title("")
    ax.text(0, 1.10 if subtitle else 1.03, title, transform=ax.transAxes,
            fontsize=13, fontweight="bold", ha="left", va="bottom")
    if subtitle:
        ax.text(0, 1.035, subtitle, transform=ax.transAxes, fontsize=9,
                color="#5b6b7c", ha="left", va="bottom")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def main() -> None:
    CSV_DIR.mkdir(parents=True, exist_ok=True)
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB)

    results = {}
    for name, sql in load_blocks(SQL_FILE):
        df = pd.read_sql(sql, con)
        df.to_csv(CSV_DIR / f"{name}.csv", index=False)
        results[name] = df

    # ---- salary tables (medians are easier in pandas than in SQLite) ----
    jobs = pd.read_sql(
        "SELECT job_id, salary_mid_k, seniority, state FROM jobs WHERE salary_mid_k IS NOT NULL",
        con,
    )
    skills = pd.read_sql("SELECT job_id, skill FROM skills", con)
    joined = skills.merge(jobs, on="job_id")
    overall = jobs["salary_mid_k"].median()

    rows = []
    for skill, group in joined.groupby("skill"):
        without = jobs.loc[~jobs["job_id"].isin(group["job_id"]), "salary_mid_k"].median()
        med = group["salary_mid_k"].median()
        rows.append(
            {
                "skill": skill,
                "postings_with_salary": len(group),
                "median_salary_k": round(med, 1),
                "median_without_skill_k": round(without, 1),
                "difference_k": round(med - without, 1),
                "difference_pct": round(100 * (med / without - 1), 1),
            }
        )
    by_skill = pd.DataFrame(rows).sort_values("median_salary_k", ascending=False)
    by_skill.to_csv(CSV_DIR / "salary_by_skill.csv", index=False)

    sen = (
        jobs.groupby("seniority")["salary_mid_k"]
        .agg(postings_with_salary="count", median_salary_k="median")
        .reset_index()
        .sort_values("median_salary_k", ascending=False)
    )
    sen["median_salary_k"] = sen["median_salary_k"].round(1)
    sen.to_csv(CSV_DIR / "salary_by_seniority.csv", index=False)

    st = (
        jobs.groupby("state")["salary_mid_k"]
        .agg(postings_with_salary="count", median_salary_k="median")
        .reset_index()
    )
    st["median_salary_k"] = st["median_salary_k"].round(1)
    st.to_csv(CSV_DIR / "salary_by_state.csv", index=False)

    # ---- chart 1: skill demand ----
    demand = results["skill_demand"].head(15).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.barh(demand["skill"], demand["pct_of_postings"], color=ACCENT, height=0.65)
    for y, (pct, n) in enumerate(zip(demand["pct_of_postings"], demand["postings"])):
        ax.text(pct + 0.6, y, f"{pct:.1f}%  ({n:,})", va="center", fontsize=9, color=INK)
    ax.set_xlabel("Share of 2,253 postings mentioning the skill")
    ax.set_xlim(0, demand["pct_of_postings"].max() * 1.22)
    tidy(
        ax,
        "SQL and Excel appear in most postings",
        "Skill mentions in 2,253 US data analyst job descriptions (Kaggle 'Data Analyst Jobs')",
    )
    fig.tight_layout()
    fig.savefig(CHART_DIR / "01_skill_demand.png", bbox_inches="tight")
    plt.close(fig)

    # ---- chart 2: salary by skill ----
    plot = by_skill[by_skill["postings_with_salary"] >= 60].sort_values("median_salary_k")
    fig, ax = plt.subplots(figsize=(9, 6))
    colors = [ACCENT_2 if v > 0 else ACCENT for v in plot["difference_k"]]
    ax.barh(plot["skill"], plot["median_salary_k"], color=colors, height=0.65)
    ax.axvline(overall, color=INK, linestyle="--", linewidth=1)
    ax.text(overall, len(plot) - 0.2, f" all postings: ${overall:.0f}k", fontsize=9,
            color=INK, va="bottom")
    for y, (med, n) in enumerate(zip(plot["median_salary_k"], plot["postings_with_salary"])):
        ax.text(med + 1, y, f"${med:.0f}k  (n={n:,})", va="center", fontsize=8.5, color=INK)
    ax.set_xlabel("Median of Glassdoor salary estimate range midpoint ($000)")
    ax.set_xlim(0, plot["median_salary_k"].max() * 1.18)
    tidy(
        ax,
        "Which skills sit with higher estimated pay",
        "Skills with at least 60 postings that carry a salary estimate; orange = above the median",
    )
    fig.tight_layout()
    fig.savefig(CHART_DIR / "02_salary_by_skill.png", bbox_inches="tight")
    plt.close(fig)

    # ---- chart 3: salary by seniority ----
    order = ["Intern", "Junior", "Mid-level", "Senior", "Lead / Manager"]
    keep = sen[sen["postings_with_salary"] >= 20]
    sen_plot = keep.set_index("seniority").reindex([o for o in order if o in set(keep["seniority"])]).reset_index()
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar(sen_plot["seniority"], sen_plot["median_salary_k"], color=ACCENT, width=0.6)
    for x, (med, n) in enumerate(zip(sen_plot["median_salary_k"], sen_plot["postings_with_salary"])):
        ax.text(x, med + 1.5, f"${med:.0f}k", ha="center", fontsize=10, fontweight="bold")
        ax.text(x, 2, f"n={n:,}", ha="center", fontsize=9, color="white")
    ax.set_ylabel("Median estimated salary ($000)")
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    tidy(ax, "Pay by job-title level", "Median of the Glassdoor estimate range midpoint")
    ax.grid(axis="x", visible=False)
    fig.tight_layout()
    fig.savefig(CHART_DIR / "03_salary_by_seniority.png", bbox_inches="tight")
    plt.close(fig)

    # ---- chart 4: top states ----
    states = results["state_summary"].head(10)
    med = st.set_index("state")["median_salary_k"]
    states = states.assign(median_salary_k=states["state"].map(med))
    order_states = states["state"].tolist()[::-1]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 5.4))
    left = states.set_index("state").loc[order_states]
    ax1.barh(left.index, left["postings"], color=ACCENT, height=0.65)
    ax1.set_title("Postings by state", loc="left", fontweight="bold", fontsize=11)
    for side in ("top", "right"):
        ax1.spines[side].set_visible(False)
    ax1.grid(axis="x", color=GRID, linewidth=0.8)
    ax1.set_axisbelow(True)
    for y, n in enumerate(left["postings"]):
        ax1.text(n + 6, y, f"{n:,}", va="center", fontsize=9)

    right = states.set_index("state").loc[order_states]
    ax2.barh(right.index, right["median_salary_k"], color=ACCENT_2, height=0.65)
    ax2.set_title("Median estimated salary ($000)", loc="left", fontweight="bold", fontsize=11)
    for side in ("top", "right"):
        ax2.spines[side].set_visible(False)
    ax2.grid(axis="x", color=GRID, linewidth=0.8)
    ax2.set_axisbelow(True)
    ax2.set_xlim(0, right["median_salary_k"].max() * 1.18)
    for y, v in enumerate(right["median_salary_k"]):
        ax2.text(v + 1, y, f"${v:.0f}k", va="center", fontsize=9)

    fig.suptitle("Median estimated salary by state",
                 x=0.012, ha="left", fontsize=13, fontweight="bold", y=0.99)
    fig.text(0.012, 0.935, "Top 10 states by posting count, ordered the same in both panels",
             fontsize=9, color="#5b6b7c")
    fig.tight_layout(rect=[0, 0, 1, 0.90])
    fig.savefig(CHART_DIR / "04_states.png", bbox_inches="tight")
    plt.close(fig)

    # ---- chart 5: skill co-occurrence ----
    top = results["skill_demand"].head(10)["skill"].tolist()
    pivot = (
        skills[skills["skill"].isin(top)]
        .merge(skills[skills["skill"].isin(top)], on="job_id")
        .groupby(["skill_x", "skill_y"])
        .size()
        .unstack(fill_value=0)
        .reindex(index=top, columns=top)
    )
    import numpy as np

    values = pivot.values.astype(float).copy()
    np.fill_diagonal(values, np.nan)  # a skill pairing with itself says nothing
    fig, ax = plt.subplots(figsize=(8.5, 7))
    cmap = plt.get_cmap("BuGn").copy()
    cmap.set_bad("#f4f6f8")
    im = ax.imshow(values, cmap=cmap, aspect="auto")
    ax.set_xticks(range(len(top)), top, rotation=45, ha="right")
    ax.set_yticks(range(len(top)), top)
    for i in range(len(top)):
        for j in range(len(top)):
            v = values[i, j]
            if i == j:
                ax.text(j, i, "—", ha="center", va="center", fontsize=9, color="#9aa7b4")
                continue
            ax.text(j, i, f"{int(v):,}", ha="center", va="center", fontsize=7.5,
                    color="white" if v > np.nanmax(values) * 0.55 else INK)
    fig.colorbar(im, ax=ax, shrink=0.8, label="postings mentioning both skills")
    tidy(ax, "Which skills travel together", "Count of postings mentioning both skills")
    ax.grid(False)
    fig.tight_layout()
    fig.savefig(CHART_DIR / "05_skill_pairs.png", bbox_inches="tight")
    plt.close(fig)

    con.close()
    print("wrote:")
    for p in sorted(CSV_DIR.glob("*.csv")):
        print(f"  {p.relative_to(ROOT)}")
    for p in sorted(CHART_DIR.glob("*.png")):
        print(f"  {p.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
