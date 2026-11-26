from typing import Dict, Any, List
from backend.models.schemas import MatchBreakdown

SENIORITY_YEARS = {
    "junior": (0, 2),
    "mid": (2, 5),
    "senior": (5, 9),
    "staff": (8, 14),
    "lead": (7, 15)
}

class CandidateJobReranker:
    def evaluate_fit(
        self,
        candidate: Dict[str, Any],
        job: Dict[str, Any],
        semantic_score: float = 0.5,
        bm25_score: float = 0.5
    ) -> MatchBreakdown:
        cand_skills = {s["skill_name"].lower(): s for s in candidate.get("skills", [])}
        job_skills = [s.lower() for s in job.get("skills", [])]

        matched = []
        missing = []
        weighted_overlap = 0.0

        for js in job_skills:
            if js in cand_skills:
                matched.append(js)
                prof = cand_skills[js].get("proficiency", "intermediate")
                weight = 1.0
                if prof == "expert":
                    weight = 1.2
                elif prof == "advanced":
                    weight = 1.1
                elif prof == "beginner":
                    weight = 0.7
                weighted_overlap += weight
            else:
                missing.append(js)

        skill_overlap_ratio = (weighted_overlap / len(job_skills)) if job_skills else 1.0
        skill_score = min(1.0, skill_overlap_ratio)

        cand_years = candidate.get("years_experience", 0)
        job_level = job.get("seniority_level", "Mid").lower()
        exp_range = SENIORITY_YEARS.get(job_level, (2, 5))
        
        if cand_years < exp_range[0]:
            deficit = exp_range[0] - cand_years
            exp_score = max(0.2, 1.0 - (deficit * 0.25))
        elif cand_years > exp_range[1] + 4:
            exp_score = 0.85
        else:
            exp_score = 1.0

        cand_expected = candidate.get("expected_salary", 0)
        job_min = job.get("salary_min", 0)
        job_max = job.get("salary_max", 0)

        if cand_expected == 0 or (job_min <= cand_expected <= job_max):
            sal_score = 1.0
        elif cand_expected < job_min:
            sal_score = 1.0
        else:
            gap = cand_expected - job_max
            sal_score = max(0.3, 1.0 - (gap / 50000.0) * 0.5)

        cand_work_mode = candidate.get("preferred_work_mode", "Any").lower()
        job_work_mode = job.get("work_mode", "").lower()
        mode_score = 1.0
        if cand_work_mode != "any" and cand_work_mode != job_work_mode:
            mode_score = 0.7 if (cand_work_mode == "hybrid" and job_work_mode == "remote") else 0.5

        final_composite = (
            0.35 * skill_score +
            0.20 * exp_score +
            0.15 * sal_score +
            0.15 * semantic_score +
            0.10 * bm25_score +
            0.05 * mode_score
        )
        final_composite = round(min(1.0, max(0.0, final_composite)), 4)

        reasoning_parts = []
        if matched:
            reasoning_parts.append(f"Strong overlap in core skills: {', '.join(matched[:4])}")
        if missing:
            reasoning_parts.append(f"Growth opportunities in: {', '.join(missing[:3])}")
        if exp_score >= 0.9:
            reasoning_parts.append(f"Experience aligns well with {job.get('seniority_level')} scope")
        if sal_score >= 0.9:
            reasoning_parts.append("Budget matches salary expectations")

        reasoning = ". ".join(reasoning_parts) + "."

        return MatchBreakdown(
            semantic_score=round(semantic_score, 3),
            bm25_score=round(bm25_score, 3),
            skill_overlap_score=round(skill_score, 3),
            matched_skills=matched,
            missing_skills=missing,
            experience_fit_score=round(exp_score, 3),
            salary_fit_score=round(sal_score, 3),
            final_score=final_composite,
            reasoning=reasoning
        )
