import time

import requests

from app.services.llm.base import LLMProvider


class RemoteQwenProvider(LLMProvider):

    def __init__(
        self,
        base_url: str,
        api_key: str,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key

    def chat(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float = 0.2,
        max_new_tokens: int = 512,
        enable_thinking: bool = False,
    ) -> str:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        create_response = requests.post(
            f"{self.base_url}/jobs",
            headers=headers,
            json={
                "messages": messages,
                "temperature": temperature,
                "max_new_tokens": max_new_tokens,
                "top_p": 0.8,
                "enable_thinking": enable_thinking,
            },
            timeout=30,
        )

        if not create_response.ok:
            raise RuntimeError(
                "Could not create Qwen job. "
                f"Status: {create_response.status_code}. "
                f"Response: {create_response.text}"
            )

        create_data = create_response.json()
        job_id = create_data["job_id"]

        for _ in range(180):
            status_response = requests.get(
                f"{self.base_url}/jobs/{job_id}",
                headers=headers,
                timeout=30,
            )

            if not status_response.ok:
                raise RuntimeError(
                    "Could not read Qwen job. "
                    f"Status: {status_response.status_code}. "
                    f"Response: {status_response.text}"
                )

            job = status_response.json()
            status = job["status"]

            if status == "completed":
                response_text = job.get("response")

                if response_text is None:
                    raise RuntimeError(
                        "Qwen job completed without a response."
                    )

                return response_text

            if status == "failed":
                raise RuntimeError(
                    "Qwen generation failed: "
                    f"{job.get('error', 'Unknown error')}"
                )

            time.sleep(2)

        raise TimeoutError(
            "Qwen job did not complete within six minutes."
        )