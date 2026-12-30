"""Standard-library measurements; values and prompts are deliberately excluded."""
import json
import logging
from collections import Counter
from contextvars import ContextVar
from threading import Lock
from time import perf_counter

request_context = ContextVar("request_context", default={})
metrics = Counter()
metrics_lock = Lock()
logger = logging.getLogger("ledgerai")


def event(stage: str, **fields):
    with metrics_lock:
        metrics[stage] += 1
        if fields.get("outcome") in {"ok", "error"}:
            metrics[f"{stage}.{fields['outcome']}"] += 1
        if isinstance(fields.get("duration_ms"), (int, float)):
            metrics[f"{stage}.duration_ms_total"] += fields["duration_ms"]
        for key in ("prompt_eval_count", "eval_count"):
            if isinstance(fields.get(key), int):
                metrics[key] += fields[key]
    logger.info(json.dumps({**request_context.get(), "stage": stage, **fields}))


def measured(stage, function, *args, **kwargs):
    start = perf_counter()
    try:
        result = function(*args, **kwargs)
    except Exception as exc:
        event(stage, outcome="error", error_type=type(exc).__name__, duration_ms=round((perf_counter()-start)*1000, 2))
        raise
    event(stage, outcome="ok", duration_ms=round((perf_counter()-start)*1000, 2))
    return result
