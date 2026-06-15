from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Iterable, Optional


try:
    from groq import Groq
except ImportError:  # pragma: no cover - handled at runtime
    Groq = None


DEFAULT_MODEL = os.getenv('GROQ_MODEL', 'llama-3.1-8b-instant')
MAX_WORDS = 100


@dataclass(frozen=True)
class NarrativeInput:
    requirement: str
    matched_evidence: str
    status: str
    frameworks: str


def _build_prompt(payload: NarrativeInput) -> str:
    return (
        "Generate an auditor friendly narrative. Keep under 100 words. "
        "Use plain language and do not add bullets or markdown. "
        f"Requirement: {payload.requirement}. "
        f"Matched evidence: {payload.matched_evidence}. "
        f"Status: {payload.status}. "
        f"Frameworks: {payload.frameworks}."
    )


def _fallback_narrative(payload: NarrativeInput) -> str:
    status = payload.status.strip().upper()
    requirement = payload.requirement.strip().rstrip('.')
    evidence = payload.matched_evidence.strip().rstrip('.')
    frameworks = payload.frameworks.strip().rstrip('.')

    parts = [
        f"{requirement}.",
        f"Evidence from {evidence} supports the control.",
        f"Requirement aligns with {frameworks}.",
        f"Current status: {status}.",
    ]
    return " ".join(parts)


def _trim_to_word_limit(text: str, max_words: int = MAX_WORDS) -> str:
    words = text.split()
    if len(words) <= max_words:
        return text.strip()
    return ' '.join(words[:max_words]).rstrip(' ,;') + '.'


def generate_narrative(
    requirement: str,
    matched_evidence: str,
    status: str,
    frameworks: str,
    *,
    client: Optional[object] = None,
) -> str:
    """Generate a concise narrative using Groq if available, else fallback locally."""
    payload = NarrativeInput(
        requirement=requirement,
        matched_evidence=matched_evidence,
        status=status,
        frameworks=frameworks,
    )

    api_key = os.getenv('GROQ_API_KEY')
    if client is None and Groq is not None and api_key:
        client = Groq(api_key=api_key)

    if client is None:
        return _trim_to_word_limit(_fallback_narrative(payload))

    prompt = _build_prompt(payload)
    response = client.chat.completions.create(
        model=DEFAULT_MODEL,
        messages=[
            {
                'role': 'system',
                'content': 'You write concise auditor-friendly compliance narratives under 100 words.',
            },
            {'role': 'user', 'content': prompt},
        ],
        temperature=0.2,
        max_tokens=120,
    )

    narrative = response.choices[0].message.content.strip()
    return _trim_to_word_limit(narrative)


def main() -> None:
    requirement = 'Data at rest must use AES256 encryption'
    matched_evidence = 'AWS KMS configured with AES256'
    status = 'COMPLIANT'
    frameworks = 'GDPR Article 32, NIST SC-7'

    narrative = generate_narrative(requirement, matched_evidence, status, frameworks)
    print(narrative)
    print(f"\nWords: {len(narrative.split())}")


if __name__ == '__main__':
    main()
