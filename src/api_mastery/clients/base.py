from __future__ import annotations

import logging
import time
from collections.abc import Mapping
from typing import Any

import requests
from requests import Response, Session
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential_jitter,
)

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


class HTTPClientError(Exception):
    """4xx errors from the API."""


class HTTPServerError(Exception):
    """5xx errors from the API."""


class RequestsClient:
    """
    A minimal, production-aware Requests client with base URL, default headers,
    timeouts, and retry/backoff for transient failures.
    """

    def __init__(
        self,
        base_url: str,
        api_key: str | None = None,
        timeout: float = 10.0,
        session: Session | None = None,
        default_headers: Mapping[str, str] | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = session or requests.Session()
        self.default_headers = {"Accept": "application/json"}
        if default_headers:
            self.default_headers.update(default_headers)
        if api_key:
            # Common bearer token convention; adjust if API uses "X-API-Key" etc.
            self.default_headers["Authorization"] = f"Bearer {api_key}"

    def _build_url(self, path: str) -> str:
        path = path.lstrip("/")
        return f"{self.base_url}/{path}"

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential_jitter(initial=0.5, max=4),
        retry=retry_if_exception_type((requests.Timeout, requests.ConnectionError)),
        reraise=True,
    )
    def request(
        self,
        method: str,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
        json: Any = None,
        headers: Mapping[str, str] | None = None,
        timeout: float | None = None,
        stream: bool = False,
    ) -> Response:
        """
        Make an HTTP request with sane defaults, minimal retries on connection/timeouts,
        and basic handling of rate limiting (429) and server errors (5xx).
        """
        url = self._build_url(path)
        hdrs = {**self.default_headers, **(headers or {})}
        to = timeout or self.timeout

        resp = self.session.request(
            method.upper(),
            url,
            params=params,
            json=json,
            headers=hdrs,
            timeout=to,
            stream=stream,
        )

        # If rate-limited or server error, respect Retry-After header once and raise to retry
        if resp.status_code in {429, 500, 502, 503, 504}:
            retry_after = resp.headers.get("Retry-After")
            if retry_after:
                try:
                    delay = float(retry_after)
                    logger.info("Retry-After header present: sleeping for %s seconds", delay)
                    time.sleep(min(delay, 10.0))
                except ValueError:
                    pass  # ignore invalid header

            # Raise a transient error to trigger tenacity retry on next attempt
            raise requests.ConnectionError(f"Transient HTTP {resp.status_code} at {url}")

        if 400 <= resp.status_code < 500:
            raise HTTPClientError(f"{resp.status_code}: {resp.text}")
        if 500 <= resp.status_code < 600:
            raise HTTPServerError(f"{resp.status_code}: {resp.text}")

        return resp

    def get_json(self, path: str, **kwargs: Any) -> Any:
        resp = self.request("GET", path, **kwargs)
        content_type = resp.headers.get("Content-Type", "")
        if "application/json" not in content_type:
            raise ValueError(f"Expected JSON response, got Content-Type: {content_type}")
        return resp.json()
