import json
import uuid
import re
from typing import Dict, Any, List, Optional
from backend.agent.memory import MemoryManager
from backend.agent.tools import ToolRegistry
from backend.models.schemas import AgentChatResponse, AgentToolCall

SYSTEM_PROMPT = """You are Affinix Copilot, an autonomous job search and career matching AI agent.
You have access to a rich suite of tools to search jobs, compute fit scores, extract skills, and generate tailored application assets.
You remember candidate preferences and context across conversation turns.

When answering, always provide structured reasoning:
1. Intent recognition
2. Tool selection and execution
3. Synthesis with actionable recommendations
"""

class AgentOrchestrator:
    def __init__(self, candidate_id: Optional[str] = None):
        self.candidate_id = candidate_id
        self.memory = MemoryManager(candidate_id=candidate_id)
        self.tools = ToolRegistry(memory_manager=self.memory)

    def process_message(self, session_id: Optional[str], user_message: str) -> AgentChatResponse:
        if not session_id:
            session_id = f"sess-{uuid.uuid4().hex[:8]}"

        self.memory.append_message(session_id=session_id, role="user", content=user_message)

        history = self.memory.get_conversation_history(session_id=session_id, limit=6)
        active_memories = self.memory.get_memories()
        candidate = self.memory.get_candidate_profile()

        executed_tools: List[AgentToolCall] = []
        structured_reasoning: Dict[str, Any] = {
            "intent": "general_inquiry",
            "detected_entities": [],
            "plan": []
        }

        msg_lower = user_message.lower()

        is_match_intent = bool(re.search(r"\b(match|fit|fit score|score for|gap|evaluate fit)\b", msg_lower))
        is_pitch_intent = bool(re.search(r"\b(pitch|cover letter|outreach|application text|apply to)\b", msg_lower))
        is_learn_intent = bool(re.search(r"\b(learn|roadmap|upskill|missing skills|how to prepare)\b", msg_lower))
        is_search_intent = bool(re.search(r"\b(search|find|show me|look for|openings?|roles?)\b", msg_lower)) and not (is_match_intent or is_pitch_intent or is_learn_intent)

        if is_match_intent:
            structured_reasoning["intent"] = "match_evaluation"
            structured_reasoning["plan"].append("Evaluate candidate-job fit using match_candidate_to_job")

            job_match = re.search(r"job-[a-z]+-\d+", user_message)
            target_job_id = job_match.group(0) if job_match else "job-ai-01"

            fit_res = self.tools.execute_tool("match_candidate_to_job", {"job_id": target_job_id})
            executed_tools.append(AgentToolCall(
                name="match_candidate_to_job",
                arguments={"job_id": target_job_id},
                output=fit_res
            ))

        elif is_pitch_intent:
            structured_reasoning["intent"] = "draft_pitch"
            structured_reasoning["plan"].append("Generate customized application pitch")

            job_match = re.search(r"job-[a-z]+-\d+", user_message)
            target_job_id = job_match.group(0) if job_match else "job-ai-01"

            pitch_res = self.tools.execute_tool("generate_personalized_pitch", {"job_id": target_job_id})
            executed_tools.append(AgentToolCall(
                name="generate_personalized_pitch",
                arguments={"job_id": target_job_id},
                output=pitch_res
            ))

        elif is_learn_intent:
            structured_reasoning["intent"] = "skill_upskilling"
            structured_reasoning["plan"].append("Generate learning roadmap for target role")

            job_match = re.search(r"job-[a-z]+-\d+", user_message)
            target_job_id = job_match.group(0) if job_match else "job-ai-01"

            roadmap_res = self.tools.execute_tool("recommend_learning_roadmap", {"job_id": target_job_id})
            executed_tools.append(AgentToolCall(
                name="recommend_learning_roadmap",
                arguments={"job_id": target_job_id},
                output=roadmap_res
            ))

        elif is_search_intent:
            structured_reasoning["intent"] = "job_search"
            structured_reasoning["plan"].append("Execute search_jobs tool with candidate query and preferences")
            
            clean_query = re.sub(r"\b(search|find|show me|look for|jobs? for|openings? in)\b", "", user_message, flags=re.I).strip()
            if not clean_query:
                clean_query = candidate.get("preferred_role", "Engineer") if candidate else "Software Engineer"
            
            work_mode = None
            if "remote" in msg_lower:
                work_mode = "Remote"
            elif "hybrid" in msg_lower:
                work_mode = "Hybrid"
            elif "onsite" in msg_lower:
                work_mode = "Onsite"
            elif active_memories:
                for m in active_memories:
                    if m.get("memory_key") == "preferred_work_mode":
                        work_mode = m.get("memory_value")

            search_args = {
                "query": clean_query,
                "mode": "hybrid",
                "limit": 4
            }
            if work_mode:
                search_args["work_mode"] = work_mode

            result = self.tools.execute_tool("search_jobs", search_args)
            executed_tools.append(AgentToolCall(
                name="search_jobs",
                arguments=search_args,
                output=result
            ))

        if any(w in msg_lower for w in ["prefer", "remote only", "target salary", "i want", "constraint"]):
            if "remote" in msg_lower:
                self.tools.execute_tool("save_candidate_preference", {
                    "category": "preference",
                    "key": "preferred_work_mode",
                    "value": "Remote"
                })
                active_memories = self.memory.get_memories()

        reply_parts = []
        if structured_reasoning["intent"] == "job_search" and executed_tools:
            tool_out = executed_tools[0].output
            jobs = tool_out.get("jobs", [])
            reply_parts.append(f"I found {len(jobs)} high-relevance opportunities matching your profile:")
            for j in jobs:
                reply_parts.append(
                    f"• **{j['title']}** at **{j['company']}** ({j['work_mode']}, {j['seniority']}) — "
                    f"Match Score: {int(j['match_score'] * 100)}%\n"
                    f"  Skills: {', '.join(j['key_skills'])} | Comp: {j['salary_range']}"
                )
            reply_parts.append("\nWould you like me to evaluate your detailed fit or draft a tailored application pitch for any of these?")

        elif structured_reasoning["intent"] == "match_evaluation" and executed_tools:
            fit = executed_tools[0].output
            if "error" in fit:
                reply_parts.append(f"Could not calculate match: {fit['error']}")
            else:
                reply_parts.append(
                    f"### Match Analysis: {fit['job_title']} at {fit['company']}\n"
                    f"• **Overall Fit Score**: {int(fit['final_match_score'] * 100)}%\n"
                    f"• **Skill Overlap**: {int(fit['skill_overlap_score'] * 100)}% ({', '.join(fit['matched_skills'])})\n"
                    f"• **Missing Core Skills**: {', '.join(fit['missing_skills']) if fit['missing_skills'] else 'None (Complete overlap!)'}\n"
                    f"• **Experience Level Alignment**: {int(fit['experience_fit_score'] * 100)}%\n\n"
                    f"**Analysis Note**: {fit['reasoning']}"
                )

        elif structured_reasoning["intent"] == "draft_pitch" and executed_tools:
            pitch = executed_tools[0].output
            reply_parts.append(f"Here is a tailored outreach pitch for **{pitch['job_title']}** at **{pitch['company']}**:\n\n{pitch['pitch']}")

        elif structured_reasoning["intent"] == "skill_upskilling" and executed_tools:
            roadmap = executed_tools[0].output
            reply_parts.append(f"### Upskilling Roadmap for {roadmap['target_role']}:\n")
            for step in roadmap.get("learning_steps", []):
                reply_parts.append(f"• **{step['skill'].upper()}** ({step['estimated_time']}): {step['recommended_action']}")

        else:
            cand_name = candidate.get("full_name") if candidate else "there"
            reply_parts.append(
                f"Hello {cand_name}! I am your Affinix AI Career Copilot. "
                f"I can search active positions across our hybrid index, compute exact candidate-job fit breakdowns, "
                f"identify skill gaps, generate tailored application pitches, and remember your job preferences across sessions. "
                f"What role or company are you interested in exploring today?"
            )

        final_reply = "\n\n".join(reply_parts)

        tool_calls_dict = [t.model_dump() for t in executed_tools]
        self.memory.append_message(
            session_id=session_id,
            role="assistant",
            content=final_reply,
            tool_calls=tool_calls_dict
        )

        return AgentChatResponse(
            session_id=session_id,
            reply=final_reply,
            structured_reasoning=structured_reasoning,
            tool_calls=executed_tools,
            active_memory=active_memories
        )
