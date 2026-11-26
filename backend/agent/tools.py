import re
import json
from typing import Dict, Any, List, Optional
from backend.search.index_manager import IndexManager
from backend.search.reranker import CandidateJobReranker
from backend.agent.memory import MemoryManager

KNOWN_SKILLS = [
    "python", "go", "rust", "c++", "java", "javascript", "typescript", "react", "next.js",
    "vue", "angular", "node.js", "fastapi", "django", "flask", "pytorch", "tensorflow",
    "transformers", "llm", "rag", "langchain", "llamaindex", "vector databases", "qdrant",
    "pinecone", "pgvector", "vllm", "triton", "docker", "kubernetes", "aws", "gcp",
    "azure", "terraform", "kafka", "redis", "postgresql", "mysql", "mongodb", "sql",
    "graphql", "rest apis", "distributed systems", "ci/cd", "microservices", "airflow",
    "spark", "recommendation systems", "search relevance", "bm25", "elasticsearch"
]

class ToolRegistry:
    def __init__(self, memory_manager: Optional[MemoryManager] = None):
        self.memory = memory_manager
        self.index_mgr = IndexManager.get_instance()
        self.reranker = CandidateJobReranker()

    def get_tool_definitions(self) -> List[Dict[str, Any]]:
        return [
            {
                "name": "search_jobs",
                "description": "Search active tech jobs using semantic or hybrid retrieval with optional filters.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string", "description": "Search keywords or natural language query"},
                        "mode": {"type": "string", "enum": ["hybrid", "semantic", "bm25"], "default": "hybrid"},
                        "seniority": {"type": "string", "description": "Optional level like Junior, Mid, Senior, Lead"},
                        "work_mode": {"type": "string", "enum": ["Remote", "Hybrid", "Onsite"]},
                        "limit": {"type": "integer", "default": 5}
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "match_candidate_to_job",
                "description": "Calculate multi-dimensional match score and skill gap between candidate profile and a job.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "job_id": {"type": "string", "description": "The unique job ID to match against"}
                    },
                    "required": ["job_id"]
                }
            },
            {
                "name": "extract_skills_from_text",
                "description": "Extract technical skills, experience indicators, and recommended job roles from free-form text or resume.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "text": {"type": "string", "description": "Resume or profile text to parse"}
                    },
                    "required": ["text"]
                }
            },
            {
                "name": "generate_personalized_pitch",
                "description": "Draft an impactful, tailored pitch highlighting candidate strengths for a specific target job.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "job_id": {"type": "string", "description": "Target job ID"}
                    },
                    "required": ["job_id"]
                }
            },
            {
                "name": "recommend_learning_roadmap",
                "description": "Analyze missing skills for a job and provide targeted learning roadmap.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "job_id": {"type": "string", "description": "Target job ID"}
                    },
                    "required": ["job_id"]
                }
            },
            {
                "name": "save_candidate_preference",
                "description": "Store a candidate preference, career objective, or constraint into persistent memory.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "category": {"type": "string", "enum": ["preference", "constraint", "goal", "feedback"]},
                        "key": {"type": "string", "description": "Attribute name such as preferred_work_mode or target_salary"},
                        "value": {"type": "string", "description": "Value of the preference"}
                    },
                    "required": ["category", "key", "value"]
                }
            }
        ]

    def execute_tool(self, tool_name: str, args: Dict[str, Any]) -> Dict[str, Any]:
        if tool_name == "search_jobs":
            query = args.get("query", "")
            mode = args.get("mode", "hybrid")
            limit = args.get("limit", 5)
            filters = {}
            if args.get("seniority"):
                filters["seniority"] = args["seniority"]
            if args.get("work_mode"):
                filters["work_mode"] = args["work_mode"]
                
            candidate = self.memory.get_candidate_profile() if self.memory else None
            results = self.index_mgr.search_jobs(
                query=query,
                mode=mode,
                filters=filters,
                candidate_profile=candidate,
                limit=limit
            )
            return {
                "count": len(results),
                "jobs": [
                    {
                        "id": r.job.id,
                        "title": r.job.title,
                        "company": r.job.company,
                        "match_score": r.score,
                        "seniority": r.job.seniority_level,
                        "work_mode": r.job.work_mode,
                        "salary_range": f"${r.job.salary_min:,} - ${r.job.salary_max:,}",
                        "key_skills": r.job.skills[:5]
                    }
                    for r in results
                ]
            }

        elif tool_name == "match_candidate_to_job":
            job_id = args.get("job_id")
            job_data = self.index_mgr.jobs_cache.get(job_id)
            if not job_data:
                return {"error": f"Job {job_id} not found"}
            candidate = self.memory.get_candidate_profile() if self.memory else None
            if not candidate:
                return {"error": "No candidate profile linked to current session"}
            
            fit = self.reranker.evaluate_fit(candidate=candidate, job=job_data)
            return {
                "job_title": job_data["title"],
                "company": job_data["company"],
                "final_match_score": fit.final_score,
                "skill_overlap_score": fit.skill_overlap_score,
                "matched_skills": fit.matched_skills,
                "missing_skills": fit.missing_skills,
                "experience_fit_score": fit.experience_fit_score,
                "salary_fit_score": fit.salary_fit_score,
                "reasoning": fit.reasoning
            }

        elif tool_name == "extract_skills_from_text":
            text = args.get("text", "").lower()
            found_skills = []
            for sk in KNOWN_SKILLS:
                pattern = r"\b" + re.escape(sk) + r"\b"
                if re.search(pattern, text):
                    found_skills.append(sk)

            years_match = re.search(r"(\d+)\+?\s+years?", text)
            years = int(years_match.group(1)) if years_match else 2

            roles = []
            if "llm" in found_skills or "rag" in found_skills or "pytorch" in found_skills:
                roles.append("AI / LLM Engineer")
            if "distributed systems" in found_skills or "kafka" in found_skills or "go" in found_skills:
                roles.append("Backend Distributed Systems Engineer")
            if "react" in found_skills or "typescript" in found_skills:
                roles.append("Full Stack / Frontend Developer")
            if not roles:
                roles.append("Software Engineer")

            return {
                "extracted_skills": found_skills,
                "estimated_years_experience": years,
                "recommended_roles": roles
            }

        elif tool_name == "generate_personalized_pitch":
            job_id = args.get("job_id")
            job_data = self.index_mgr.jobs_cache.get(job_id)
            if not job_data:
                return {"error": f"Job {job_id} not found"}
            candidate = self.memory.get_candidate_profile() if self.memory else None
            cand_name = candidate.get("full_name", "Candidate") if candidate else "Candidate"
            cand_skills = [s["skill_name"] for s in candidate.get("skills", [])] if candidate else []
            overlap = [s for s in job_data.get("skills", []) if s in cand_skills]
            
            pitch = (
                f"Hi {job_data['company']} Team,\n\n"
                f"I am excited to apply for the {job_data['title']} role. With direct experience across "
                f"{', '.join(overlap[:3]) if overlap else 'modern backend and ML architecture'}, "
                f"I have built production-grade systems focused on reliability, low latency, and scalable data pipelines. "
                f"My background in {candidate.get('preferred_role', 'software engineering') if candidate else 'engineering'} "
                f"aligns directly with {job_data['company']}'s mission. I look forward to discussing how my skills can drive immediate impact."
            )
            return {"job_title": job_data["title"], "company": job_data["company"], "pitch": pitch}

        elif tool_name == "recommend_learning_roadmap":
            job_id = args.get("job_id")
            job_data = self.index_mgr.jobs_cache.get(job_id)
            if not job_data:
                return {"error": f"Job {job_id} not found"}
            candidate = self.memory.get_candidate_profile() if self.memory else None
            fit = self.reranker.evaluate_fit(candidate=candidate or {}, job=job_data)
            roadmap = []
            for missing_skill in fit.missing_skills:
                roadmap.append({
                    "skill": missing_skill,
                    "recommended_action": f"Complete hands-on implementation project using {missing_skill.capitalize()}",
                    "estimated_time": "1-2 weeks"
                })
            return {
                "target_role": f"{job_data['title']} at {job_data['company']}",
                "missing_skills_count": len(fit.missing_skills),
                "learning_steps": roadmap
            }

        elif tool_name == "save_candidate_preference":
            cat = args.get("category", "preference")
            key = args.get("key", "")
            val = args.get("value", "")
            if self.memory:
                self.memory.save_memory(memory_type=cat, key=key, value=val)
            return {"status": "saved", "key": key, "value": val}

        return {"error": f"Unknown tool: {tool_name}"}
