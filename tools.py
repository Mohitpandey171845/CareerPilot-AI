"""CareerPilot AI data tools with normalized skill matching."""
import csv
import json
import re
from collections import Counter
from pathlib import Path
from pypdf import PdfReader

JOBS_FILE = Path(__file__).parent / "data" / "jobs.csv"

ALIASES = {
    "dsa": "data structures and algorithms",
    "data structures": "data structures and algorithms",
    "algorithms": "data structures and algorithms",
    "data structures & algorithms": "data structures and algorithms",
    "oop": "object-oriented programming",
    "oops": "object-oriented programming",
    "object oriented programming": "object-oriented programming",
    "object-oriented programming": "object-oriented programming",
    "rest apis": "rest api", "restful api": "rest api", "restful apis": "rest api",
    "js": "javascript", "ts": "typescript", "k8s": "kubernetes",
    "amazon web services": "aws", "powerbi": "power bi", "node": "node.js",
    "express": "express.js", "postgres": "postgresql", "ml": "machine learning",
    "ci cd": "ci/cd",
}

def normalize_skill(skill):
    value = re.sub(r"\s+", " ", str(skill or "").strip().lower())
    value = value.strip(" •-*")
    return ALIASES.get(value, value)

def normalize_skills(skills):
    if isinstance(skills, str):
        skills = [skills]
    return {normalize_skill(s) for s in (skills or []) if normalize_skill(s)}

def read_resume_text(pdf_file):
    reader = PdfReader(pdf_file)
    return "\n".join(page.extract_text() or "" for page in reader.pages).strip()

def load_jobs(path=JOBS_FILE):
    with open(path, newline="", encoding="utf-8") as f:
        jobs = list(csv.DictReader(f))
    for job in jobs:
        job["skills"] = [normalize_skill(s) for s in job.get("skills", "").split(";") if s.strip()]
    return jobs

def search_jobs(skills, role_keywords="", batch="", top_k=5):
    candidate = normalize_skills(skills)
    keywords = set(re.findall(r"[a-z0-9+#.]+", str(role_keywords or "").lower()))
    results = []
    for job in load_jobs():
        if batch and job.get("batch") and batch not in job["batch"]:
            continue
        required = set(job["skills"])
        matched = sorted(required & candidate)
        missing = sorted(required - candidate)
        coverage = round(100 * len(matched) / len(required)) if required else 0
        title_words = set(re.findall(r"[a-z0-9+#.]+", job.get("title", "").lower()))
        score = min(100, coverage + (5 if keywords & title_words else 0))
        results.append({
            "job_id": job.get("job_id", ""), "title": job.get("title", "Unknown Role"),
            "company": job.get("company", "N/A"), "location": job.get("location", "N/A"),
            "match_score": score, "skill_coverage": coverage,
            "matched_skills": matched, "missing_skills": missing,
            "reason": f"Matched {len(matched)} out of {len(required)} required skills.",
            "apply_link": job.get("apply_link", ""),
        })
    results.sort(key=lambda x: (x["match_score"], x["skill_coverage"]), reverse=True)
    return json.dumps(results[:max(1, int(top_k))])

def skill_gap_report(skills, job_ids):
    candidate = normalize_skills(skills)
    ids = set(job_ids or [])
    jobs = [j for j in load_jobs() if j.get("job_id") in ids]
    counts = Counter(s for j in jobs for s in set(j["skills"]) if s not in candidate)
    return json.dumps([
        {"skill": s, "missing_in_jobs": n, "out_of": len(jobs),
         "priority": "High" if n >= max(2, (len(jobs)+1)//2) else "Medium"}
        for s, n in counts.most_common()
    ])

def get_job_details(job_id):
    for job in load_jobs():
        if job.get("job_id") == job_id:
            return json.dumps(job)
    return json.dumps({"error": f"No job with id {job_id}"})

TOOLS = [
    {"type":"function","function":{"name":"search_jobs","description":"Rank dataset jobs by normalized skill overlap and role keywords.","parameters":{"type":"object","properties":{"skills":{"type":"array","items":{"type":"string"}},"role_keywords":{"type":"string"},"batch":{"type":"string"},"top_k":{"type":"integer"}},"required":["skills"]}}},
    {"type":"function","function":{"name":"skill_gap_report","description":"Find missing skills after matching common aliases such as DSA and OOP.","parameters":{"type":"object","properties":{"skills":{"type":"array","items":{"type":"string"}},"job_ids":{"type":"array","items":{"type":"string"}}},"required":["skills","job_ids"]}}},
    {"type":"function","function":{"name":"get_job_details","description":"Get full details for one job in the local dataset.","parameters":{"type":"object","properties":{"job_id":{"type":"string"}},"required":["job_id"]}}},
]
TOOL_FUNCTIONS = {"search_jobs":search_jobs,"skill_gap_report":skill_gap_report,"get_job_details":get_job_details}
