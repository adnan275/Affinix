import json
from pathlib import Path
from backend.core.database import db_session, init_db
from backend.core.config import DATA_DIR

def seed_database():
    init_db()
    with db_session() as conn:
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM jobs;")
        job_count = cursor.fetchone()[0]
        
        if job_count == 0:
            jobs_file = DATA_DIR / "seed_jobs.json"
            if jobs_file.exists():
                with open(jobs_file, "r") as f:
                    jobs = json.load(f)
                for j in jobs:
                    cursor.execute("""
                    INSERT INTO jobs (id, title, company, description, requirements, skills, seniority_level, work_mode, location, salary_min, salary_max, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        j["id"], j["title"], j["company"], j["description"], j["requirements"],
                        json.dumps(j["skills"]), j["seniority_level"], j["work_mode"], j["location"],
                        j["salary_min"], j["salary_max"], j.get("status", "active")
                    ))
                    
        cursor.execute("SELECT COUNT(*) FROM candidates;")
        candidate_count = cursor.fetchone()[0]
        
        if candidate_count == 0:
            candidates_file = DATA_DIR / "seed_candidates.json"
            if candidates_file.exists():
                with open(candidates_file, "r") as f:
                    candidates = json.load(f)
                for c in candidates:
                    cursor.execute("""
                    INSERT INTO candidates (id, full_name, email, headline, summary, years_experience, preferred_role, preferred_work_mode, expected_salary, location)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        c["id"], c["full_name"], c["email"], c["headline"], c["summary"],
                        c["years_experience"], c["preferred_role"], c["preferred_work_mode"],
                        c["expected_salary"], c["location"]
                    ))
                    for sk in c.get("skills", []):
                        cursor.execute("""
                        INSERT INTO candidate_skills (candidate_id, skill_name, proficiency, years_experience)
                        VALUES (?, ?, ?, ?)
                        """, (c["id"], sk["skill_name"], sk.get("proficiency", "intermediate"), sk.get("years_experience", 1.0)))

if __name__ == "__main__":
    seed_database()
