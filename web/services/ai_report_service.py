
import json
import time

from dataclasses import dataclass

from google import genai
from google.genai import types

from web.services.ai_report_payload import (
    build_ai_report_payload,
)

from web.services.ai_report_prompt import (
    SYSTEM_INSTRUCTION,
    REPORT_RESPONSE_SCHEMA,
    build_report_prompt,
)


# ==========================================
# 1. Vertex AI 설정
# ==========================================

PROJECT_ID = "lulu260902"

LOCATION = "global"

MODEL_NAME = "gemini-3.1-flash-lite"

TEMPERATURE = 0.2

MAX_OUTPUT_TOKENS = 1024

TIMEOUT_MS = 30000


# ==========================================
# 2. AI 분석 결과 객체
# ==========================================

@dataclass(frozen=True)
class AIReportResult:

    taste_analysis: str

    recommendation_reason: str

    subscription_strategy: str

    model_name: str

    elapsed_time: float

    prompt_tokens: int

    output_tokens: int

    total_tokens: int


# ==========================================
# 3. AI 분석 전용 예외
# ==========================================

class AIReportError(Exception):

    """AI 분석 리포트 생성 실패."""

    pass


# ==========================================
# 4. Gemini 응답 검증
# ==========================================

def validate_report_response(data):

    if not isinstance(data, dict):

        raise AIReportError(
            "AI 응답이 JSON 객체가 아닙니다."
        )

    required_fields = [
        "taste_analysis",
        "recommendation_reason",
        "subscription_strategy",
    ]

    validated = {}

    for field in required_fields:

        value = data.get(field)

        if not isinstance(value, str):

            raise AIReportError(
                f"AI 응답 필드 오류: {field}"
            )

        value = value.strip()

        if not value:

            raise AIReportError(
                f"AI 응답 필드가 비어 있습니다: {field}"
            )

        validated[field] = value

    return validated


# ==========================================
# 5. 토큰 사용량 추출
# ==========================================

def extract_token_usage(response):

    usage = response.usage_metadata

    if usage is None:

        return 0, 0, 0

    prompt_tokens = (
        usage.prompt_token_count or 0
    )

    output_tokens = (
        usage.candidates_token_count or 0
    )

    total_tokens = (
        usage.total_token_count or 0
    )

    return (
        prompt_tokens,
        output_tokens,
        total_tokens,
    )


# ==========================================
# 6. Gemini API 호출
# ==========================================

def generate_ai_report(
    payload,
) -> AIReportResult:

    client = None

    try:

        prompt = build_report_prompt(
            payload
        )

        client = genai.Client(
            vertexai=True,
            project=PROJECT_ID,
            location=LOCATION,
            http_options=types.HttpOptions(
                timeout=TIMEOUT_MS,
            ),
        )

        print(
            "[AI] Generating analysis report...",
            flush=True,
        )

        start = time.perf_counter()

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,

            config=types.GenerateContentConfig(
                system_instruction=(
                    SYSTEM_INSTRUCTION
                ),

                temperature=TEMPERATURE,

                max_output_tokens=(
                    MAX_OUTPUT_TOKENS
                ),

                response_mime_type=(
                    "application/json"
                ),

                response_schema=(
                    REPORT_RESPONSE_SCHEMA
                ),
            ),
        )

        elapsed = (
            time.perf_counter() - start
        )

        # 응답 생성 완료 여부 확인

        if not response.candidates:

            raise AIReportError(
                "Gemini 응답이 생성되지 않았습니다."
            )

        finish_reason = (
            response.candidates[0].finish_reason
        )

        if finish_reason != types.FinishReason.STOP:

            raise AIReportError(
                f"AI 응답 생성 미완료: {finish_reason}"
            )

        # JSON 응답 파싱

        if not response.text:

            raise AIReportError(
                "Gemini 응답이 비어 있습니다."
            )

        data = json.loads(
            response.text
        )

        validated = validate_report_response(
            data
        )

        # 토큰 사용량 확인

        (
            prompt_tokens,
            output_tokens,
            total_tokens,
        ) = extract_token_usage(
            response
        )

        # 결과 객체 생성

        report = AIReportResult(
            taste_analysis=(
                validated["taste_analysis"]
            ),

            recommendation_reason=(
                validated["recommendation_reason"]
            ),

            subscription_strategy=(
                validated["subscription_strategy"]
            ),

            model_name=MODEL_NAME,

            elapsed_time=elapsed,

            prompt_tokens=prompt_tokens,

            output_tokens=output_tokens,

            total_tokens=total_tokens,
        )

        # 성능 측정 로그

        print(
            "\n" + "=" * 55,
            flush=True,
        )

        print(
            "[AI] REPORT GENERATION PERFORMANCE"
        )

        print("=" * 55)

        print(
            f"Model         : {MODEL_NAME}"
        )

        print(
            f"Location      : {LOCATION}"
        )

        print(
            f"API elapsed   : {elapsed:.2f}s"
        )

        print(
            f"Prompt tokens : {prompt_tokens:,}"
        )

        print(
            f"Output tokens : {output_tokens:,}"
        )

        print(
            f"Total tokens  : {total_tokens:,}"
        )

        print(
            "=" * 55 + "\n",
            flush=True,
        )

        return report

    except AIReportError:

        raise

    except json.JSONDecodeError as exc:

        raise AIReportError(
            "AI 응답을 분석할 수 없습니다."
        ) from exc

    except Exception as exc:

        print(
            f"[AI ERROR] {type(exc).__name__}: {exc}",
            flush=True,
        )

        raise AIReportError(
            "AI 분석 리포트 생성에 실패했습니다."
        ) from exc

    finally:

        if client is not None:

            client.close()


# ==========================================
# 7. 추천 결과 기반 AI 분석 실행
# ==========================================

def run_ai_report(
    request,
    result,
) -> AIReportResult:

    try:

        payload = build_ai_report_payload(
            request,
            result,
        )

        return generate_ai_report(
            payload
        )

    except AIReportError:

        raise

    except Exception as exc:

        print(
            f"[AI PAYLOAD ERROR] {type(exc).__name__}: {exc}",
            flush=True,
        )

        raise AIReportError(
            "AI 분석용 데이터를 구성하지 못했습니다."
        ) from exc
