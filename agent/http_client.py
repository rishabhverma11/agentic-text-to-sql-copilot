"""Only transient transport failures and retryable status codes get retried."""
import random
import time

import httpx

from agent.observability import event


def request_json(method, url, *, timeout=120, **kwargs):
    for attempt in range(2):
        try:
            response = httpx.request(method, url, timeout=httpx.Timeout(timeout, connect=5), **kwargs)
            response.raise_for_status()
            return response.json()
        except (httpx.TransportError, httpx.HTTPStatusError) as exc:
            transient = isinstance(exc, httpx.TransportError) or exc.response.status_code in {429, 502, 503, 504}
            if not transient or attempt == 1:
                raise
            event("http_retry", attempt=attempt+1, error_type=type(exc).__name__)
            time.sleep(0.3 * 2**attempt + random.uniform(0, 0.2))
