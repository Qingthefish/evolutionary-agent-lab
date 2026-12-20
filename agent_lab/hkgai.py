"""Course-issued HKGAI endpoint with the existing strict chat/tool protocol.

Address per course announcement 663770, 2026-12-17. The local settings
select the model ID per the course update on 2026-12-18.
Only the issued service is used; no Studio endpoint or provider fallback.
"""

from .deepseek import DeepSeekClient, DeepSeekHTTP


class HKGAIHTTP(DeepSeekHTTP):
    """Same bounded no-redirect/no-retry HTTP boundary, separate fixed host."""

    # Identify this course client consistently for discovery and generation.
    user_agent = "EvolutionaryAgentLab/1.0 (ARIN5202 course project)"
    endpoint = "https://test-new-api.hkchat.app/v1/chat/completions"


class HKGAIClient(DeepSeekClient):
    """Use standard chat fields; do not send DeepSeek-specific thinking options.

    Strict usage, tool-call IDs and finish checks remain unchanged. Unsupported
    or truncated responses release no tools; live compatibility needs evidence.
    """

    request_options = {}
