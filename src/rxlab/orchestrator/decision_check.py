"""Karar çıktısı denetimi: biçim (parse_decision) + düşünme uzunluğu (tokenizer gerekir)."""

from rxlab.contracts.decision import DecisionOutput, FormatError, parse_decision
from rxlab.orchestrator.client import ModelClient
from rxlab.selected_config import THINK_LIMIT_TOKENS


def check_decision(
    text: str, client: ModelClient, *, think_limit: int = THINK_LIMIT_TOKENS
) -> DecisionOutput:
    """Biçim hataları FormatError olarak aynen yükselir; düşünme sınırı aşılırsa THINK_TOO_LONG."""
    output = parse_decision(text)
    if output.thinking:
        tokens = client.count_tokens(output.thinking)
        if tokens > think_limit:
            raise FormatError("THINK_TOO_LONG", f"{tokens} > {think_limit} token")
    return output
