-- Analysis queries for the Data Analyst Jobs dataset.
-- Each block starts with "-- name:" and is executed by analyse.py.
-- Results are written to outputs/csv/<name>.csv.

-- name: dataset_overview
-- description: How many postings, how many carry a Glassdoor salary estimate, how many skills are tracked.
SELECT
    (SELECT COUNT(*) FROM jobs)                              AS postings,
    (SELECT COUNT(*) FROM jobs WHERE has_salary = 1)         AS postings_with_salary,
    (SELECT COUNT(DISTINCT skill) FROM skills)               AS skills_tracked,
    (SELECT COUNT(DISTINCT company) FROM jobs)               AS companies,
    (SELECT COUNT(DISTINCT state) FROM jobs)                 AS states;

-- name: skill_demand
-- description: Share of the 2,253 postings whose description mentions each skill.
SELECT
    skill,
    COUNT(*)                                                  AS postings,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM jobs), 1)  AS pct_of_postings
FROM skills
GROUP BY skill
ORDER BY postings DESC;

-- name: skill_pairs
-- description: Which skills are asked for together (top 30 pairs by postings).
SELECT
    a.skill AS skill_a,
    b.skill AS skill_b,
    COUNT(*) AS postings
FROM skills a
JOIN skills b ON a.job_id = b.job_id AND a.skill < b.skill
GROUP BY a.skill, b.skill
ORDER BY postings DESC
LIMIT 30;

-- name: skills_per_posting
-- description: How many tracked skills a single posting asks for.
SELECT
    skills_mentioned,
    COUNT(*) AS postings
FROM (SELECT job_id, COUNT(*) AS skills_mentioned FROM skills GROUP BY job_id)
GROUP BY skills_mentioned
ORDER BY skills_mentioned;

-- name: core_stack
-- description: How often SQL appears alone or alongside the other core tools.
WITH stack AS (
    SELECT
        job_id,
        MAX(CASE WHEN skill = 'SQL'      THEN 1 ELSE 0 END) AS sql_,
        MAX(CASE WHEN skill = 'Excel'    THEN 1 ELSE 0 END) AS excel,
        MAX(CASE WHEN skill = 'Python'   THEN 1 ELSE 0 END) AS python,
        MAX(CASE WHEN skill = 'Tableau'  THEN 1 ELSE 0 END) AS tableau,
        MAX(CASE WHEN skill = 'Power BI' THEN 1 ELSE 0 END) AS power_bi
    FROM skills
    GROUP BY job_id
)
SELECT
    (SELECT COUNT(*) FROM jobs)          AS all_postings,
    SUM(sql_)                            AS sql,
    SUM(sql_ * excel)                    AS sql_and_excel,
    SUM(sql_ * python)                   AS sql_and_python,
    SUM(sql_ * tableau)                  AS sql_and_tableau,
    SUM(sql_ * power_bi)                 AS sql_and_power_bi,
    SUM(CASE WHEN sql_ = 0 THEN 1 ELSE 0 END) AS no_sql_mentioned
FROM stack;

-- name: seniority_summary
-- description: Postings and average estimated salary by seniority level.
SELECT
    seniority,
    COUNT(*)                                        AS postings,
    SUM(has_salary)                                 AS with_salary,
    ROUND(AVG(salary_mid_k), 1)                     AS avg_salary_mid_k,
    ROUND(MIN(salary_mid_k), 1)                     AS min_salary_mid_k,
    ROUND(MAX(salary_mid_k), 1)                     AS max_salary_mid_k
FROM jobs
GROUP BY seniority
ORDER BY postings DESC;

-- name: salary_bands
-- description: Distribution of postings across estimated salary bands.
SELECT
    CASE
        WHEN salary_mid_k IS NULL THEN 'No estimate'
        WHEN salary_mid_k < 50  THEN 'Under $50k'
        WHEN salary_mid_k < 75  THEN '$50k-$75k'
        WHEN salary_mid_k < 100 THEN '$75k-$100k'
        ELSE '$100k+'
    END AS salary_band,
    COUNT(*) AS postings
FROM jobs
GROUP BY salary_band
ORDER BY postings DESC;

-- name: state_summary
-- description: Where the postings are, with average estimated salary.
SELECT
    state,
    COUNT(*)                        AS postings,
    SUM(has_salary)                 AS with_salary,
    ROUND(AVG(salary_mid_k), 1)     AS avg_salary_mid_k
FROM jobs
GROUP BY state
ORDER BY postings DESC;

-- name: sector_summary
-- description: Postings by sector.
SELECT
    sector,
    COUNT(*)                    AS postings,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM jobs), 1) AS pct_of_postings,
    ROUND(AVG(salary_mid_k), 1) AS avg_salary_mid_k
FROM jobs
GROUP BY sector
ORDER BY postings DESC;

-- name: company_size_summary
-- description: Postings and average estimated salary by employer size band.
SELECT
    company_size,
    COUNT(*)                    AS postings,
    ROUND(AVG(salary_mid_k), 1) AS avg_salary_mid_k,
    ROUND(AVG(rating), 2)       AS avg_glassdoor_rating
FROM jobs
GROUP BY company_size
ORDER BY postings DESC;

-- name: seniority_skill_profile
-- description: The five most-requested skills at each seniority level.
SELECT seniority, skill, postings FROM (
    SELECT
        j.seniority,
        s.skill,
        COUNT(*) AS postings,
        RANK() OVER (PARTITION BY j.seniority ORDER BY COUNT(*) DESC) AS rnk
    FROM jobs j
    JOIN skills s ON s.job_id = j.job_id
    GROUP BY j.seniority, s.skill
)
WHERE rnk <= 5
ORDER BY seniority, rnk;

-- name: easy_apply
-- description: Share of postings flagged Easy Apply.
SELECT
    CASE WHEN easy_apply = 1 THEN 'Easy Apply' ELSE 'Standard application' END AS route,
    COUNT(*) AS postings,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM jobs), 1) AS pct_of_postings
FROM jobs
GROUP BY route;
