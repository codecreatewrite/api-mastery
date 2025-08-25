from __future__ import annotations

from collections.abc import Callable
from typing import TypeVar

from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential_jitter

T = TypeVar("T")


def transient_retry(
    attempts: int = 3, initial: float = 0.5, max_wait: float = 4.0
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """
    Decorator for simple transient network retries (timeouts/connection errors).
    """

    def _wrap(fn: Callable[..., T]) -> Callable[..., T]:
        return retry(
            stop=stop_after_attempt(attempts),
            wait=wait_exponential_jitter(initial=initial, max=max_wait),
            retry=retry_if_exception_type((TimeoutError, ConnectionError)),
            reraise=True,
        )(fn)

    return _wrap
