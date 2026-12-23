"""Chat model factory and helpers shared by both flows."""

import re

from rag.config import Settings


class FlowError(Exception):
    """A readable error from a flow (model unreachable, timeout, bad credentials).

    Messages never include keys or raw stack traces.
    """


def make_chat_model(settings: Settings):
    from langchain_openai import ChatOpenAI

    return ChatOpenAI(
        base_url=settings.llm_base_url,
        api_key=settings.llm_api_key,
        model=settings.llm_model,
        temperature=settings.chat_temperature,
        timeout=settings.chat_timeout,
        max_retries=1,
    )


def call_llm(llm, system: str, human: str) -> str:
    """One chat call returning plain text. Any failure becomes a FlowError."""
    try:
        reply = llm.invoke([("system", system), ("human", human)])
    except Exception as exc:
        name = type(exc).__name__
        if "Timeout" in name:
            hint = "The model timed out."
        elif "Auth" in name or "Permission" in name:
            hint = "The model rejected the credentials; check LLM_API_KEY."
        elif "Connection" in name:
            hint = "Could not reach the model; check LLM_BASE_URL and your network."
        else:
            hint = f"The model call failed ({name})."
        raise FlowError(hint) from None
    content = getattr(reply, "content", reply)
    if isinstance(content, list):  # content blocks
        content = "".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in content)
    return str(content).strip()


def is_yes(text: str) -> bool:
    """True only when the reply is exactly 'yes' (ignoring case, whitespace and punctuation)."""
    return re.sub(r"[^\w]", "", text).lower() == "yes"


_CITATION = re.compile(r"\[([^\[\]]+)\]")


def split_citations(answer: str, valid: set[str]) -> tuple[list[str], list[str]]:
    """Bracketed citations in the answer, split into (verified, unverified).

    Verified ones match something that was actually retrieved. Order is kept, no duplicates.
    """
    verified: list[str] = []
    unverified: list[str] = []
    for raw in _CITATION.findall(answer):
        cite = raw.strip()
        bucket = verified if cite in valid else unverified
        if cite not in bucket:
            bucket.append(cite)
    return verified, unverified
