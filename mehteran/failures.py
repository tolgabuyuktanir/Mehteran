"""What kind of failure an error text of an AI tool describes: whether the same model may be asked again, and what the
run page advises (engine.py, ui/runs.js).

kind(text) -> one of
- "signin":  the tool's sign-in is gone
- "credit":  the account has no money left (a usage limit resets by itself, this does not)
- "long":    the text does not fit the model's context
- "model":   the service does not know the model, or this account may not use it
- "missing": the tool is not installed, it refuses this kind of account, or a model of the user's own needs its trial; Mehteran's own message says what to do
- "offline": no connection to the service
- "timeout": no answer in time
- "":        anything else

The tools give no error codes that all of them share, so the words decide. Mehteran's own messages come from the
worker process as text without their key: they are recognised in every language of the interface.
"""

from __future__ import annotations

import re
from functools import lru_cache

FINAL = ("signin", "credit", "long", "model", "missing")  # the same call would fail again: it is not repeated

_KINDS = (
    ("credit", r"credit balance is too low|insufficient[_ ](quota|credits?|funds|balance)|payment required|\bHTTP 402\b"),
    ("long", r"(prompt|input|request|conversation) is too (long|large)|context_length_exceeded|maximum context length|"
             r"exceeds? (the )?(model'?s )?(maximum )?(context|input token)|input token count[^\n]{0,60}exceeds|"
             r"ran out of room in the model'?s context"),
    ("model", r"model[_ ]not[_ ]found|(unknown|invalid|unsupported) model\b|issue with the selected model|"
              r"\bmodel\b[^\n]{0,80}(does not exist|is not (supported|available|found)|not found)"),
    ("signin", r"\b401\b|unauthori[sz]ed|not (logged|signed) in|/login\b|(log|sign) ?in again|please (log|sign) ?in|"
               r"authenticat|oauth|(invalid|expired|missing) (api key|token|credentials)"),
    ("offline", r"\bENOTFOUND\b|\bEAI_AGAIN\b|\bECONN(REFUSED|RESET)\b|getaddrinfo|network is unreachable|"
                r"could not resolve host|connection (refused|reset|error)|fetch failed"),
)
_WORDS = tuple((kind, re.compile(words, re.I)) for kind, words in _KINDS)
_OWN = {"ollama_too_long": "long", "command_not_found": "missing", "account_refused": "missing", "card_changed": "missing", "card_try_first": "missing",
        "no_answer_in_time": "timeout", "node_timeout": "timeout"}


@lru_cache(maxsize=1)
def _own_messages() -> list[tuple[str, re.Pattern]]:
    from . import i18n
    return [(kind, re.compile(r"[^\n]{1,500}?".join(re.escape(part) for part in re.split(r"\{\w+\}", text))))
            for key, kind in _OWN.items() for text in i18n.MESSAGES[key].values()]


def kind(text: str | None) -> str:
    text = text or ""
    return next((name for name, words in (*_own_messages(), *_WORDS) if words.search(text)), "")


def is_credit(text: str | None) -> bool:
    return bool(_WORDS[0][1].search(text or ""))
