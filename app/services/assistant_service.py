import json
import re

from app.rag.chroma_service import ChromaService
from app.repositories.job_repository import JobRepository
from app.repositories.resume_repository import ResumeRepository
from app.schemas.assistant import AgentDecision
from app.services.llm.base import LLMProvider
from app.tools.interview_questions_tool import (
    generate_interview_questions_tool,
)
from app.tools.match_analysis_tool import analyze_match_tool
from app.tools.recommendation_tool import recommend_jobs_tool
from app.tools.resume_improvement_tool import (
    generate_resume_improvements_tool,
)


class AssistantService:
    def __init__(
        self,
        resume_repository: ResumeRepository,
        job_repository: JobRepository,
        chroma_service: ChromaService,
        llm_provider: LLMProvider,
    ):
        self.resume_repository = resume_repository
        self.job_repository = job_repository
        self.chroma_service = chroma_service
        self.llm_provider = llm_provider

    def process_message(
        self,
        user_message: str,
    ) -> dict:
        decision = self._select_tool(
            user_message=user_message
        )

        if decision.tool == "recommend_jobs":
            self._require_resume_id(decision)

            result = recommend_jobs_tool(
                resume_id=decision.resume_id,
                limit=decision.limit,
                chroma_service=self.chroma_service,
                job_repository=self.job_repository,
            )

            return {
                "tool_used": decision.tool,
                "response": (
                    f"Found {len(result)} relevant job "
                    "recommendations."
                    if result
                    else "No sufficiently relevant jobs were found."
                ),
                "data": result,
            }

        if decision.tool == "analyze_match":
            self._require_resume_and_job_ids(decision)

            result = analyze_match_tool(
                resume_id=decision.resume_id,
                job_id=decision.job_id,
                resume_repository=self.resume_repository,
                job_repository=self.job_repository,
                llm_provider=self.llm_provider,
            )

            return {
                "tool_used": decision.tool,
                "response": (
                    result.match_summary
                    or "Resume and job match analyzed."
                ),
                "data": result.model_dump(),
            }

        if decision.tool == "generate_interview_questions":
            self._require_resume_and_job_ids(decision)

            result = generate_interview_questions_tool(
                resume_id=decision.resume_id,
                job_id=decision.job_id,
                resume_repository=self.resume_repository,
                job_repository=self.job_repository,
                llm_provider=self.llm_provider,
            )

            return {
                "tool_used": decision.tool,
                "response": (
                    "Interview questions generated successfully."
                ),
                "data": result.model_dump(),
            }

        if decision.tool == "generate_resume_improvements":
            self._require_resume_and_job_ids(decision)

            result = generate_resume_improvements_tool(
                resume_id=decision.resume_id,
                job_id=decision.job_id,
                resume_repository=self.resume_repository,
                job_repository=self.job_repository,
                llm_provider=self.llm_provider,
            )

            return {
                "tool_used": decision.tool,
                "response": (
                    "Resume improvement suggestions generated "
                    "successfully."
                ),
                "data": result.model_dump(),
            }

        return {
            "tool_used": "general_response",
            "response": (
                decision.message
                or self._generate_general_response(
                    user_message=user_message
                )
            ),
            "data": None,
        }

    def _select_tool(
        self,
        user_message: str,
    ) -> AgentDecision:
        schema = AgentDecision.model_json_schema()

        prompt = f"""
You are the routing agent for an AI career assistant.

Choose exactly one tool based on the user's request.

Available tools:

1. recommend_jobs
Use when the user wants job recommendations for a resume.
Requires resume_id.
A limit is optional and defaults to 5.

2. analyze_match
Use when the user wants to compare a resume with a specific job.
Requires resume_id and job_id.

3. generate_interview_questions
Use when the user wants interview questions for a resume and job.
Requires resume_id and job_id.

4. generate_resume_improvements
Use when the user wants resume improvement suggestions for a
specific job.
Requires resume_id and job_id.

5. general_response
Use when no tool is needed or required IDs are missing.

Rules:
- Extract resume_id and job_id only when explicitly present.
- Never invent an ID.
- When required IDs are missing, select general_response.
- For missing IDs, set message to a clear request for those IDs.
- Keep limit between 1 and 50.
- Return only valid JSON matching the supplied schema.

JSON schema:

{json.dumps(schema, indent=2)}

User message:

{user_message}
"""

        response_text = self.llm_provider.chat(
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            temperature=0,
            max_new_tokens=500,
            enable_thinking=False,
        )

        json_text = self._extract_json(
            response_text
        )

        return AgentDecision.model_validate_json(
            json_text
        )

    def _generate_general_response(
        self,
        user_message: str,
    ) -> str:
        prompt = f"""
You are an AI career assistant.

Answer the user's message briefly and helpfully.

Available features:
- Recommend jobs using a stored resume
- Analyze a resume against a selected job
- Generate interview questions
- Suggest resume improvements

Do not claim that an action was completed unless a tool was used.

User message:

{user_message}
"""

        return self.llm_provider.chat(
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            temperature=0.2,
            max_new_tokens=500,
            enable_thinking=False,
        ).strip()

    @staticmethod
    def _require_resume_id(
        decision: AgentDecision,
    ) -> None:
        if decision.resume_id is None:
            raise ValueError(
                "A resume_id is required for job recommendations"
            )

    @staticmethod
    def _require_resume_and_job_ids(
        decision: AgentDecision,
    ) -> None:
        if decision.resume_id is None:
            raise ValueError(
                "A resume_id is required"
            )

        if decision.job_id is None:
            raise ValueError(
                "A job_id is required"
            )

    @staticmethod
    def _extract_json(
        response_text: str,
    ) -> str:
        cleaned = response_text.strip()

        code_block_match = re.search(
            r"```(?:json)?\s*(\{.*\})\s*```",
            cleaned,
            flags=re.DOTALL,
        )

        if code_block_match:
            return code_block_match.group(1)

        start = cleaned.find("{")
        end = cleaned.rfind("}")

        if start == -1 or end == -1:
            raise ValueError(
                "The agent did not return a valid tool decision"
            )

        return cleaned[start:end + 1]