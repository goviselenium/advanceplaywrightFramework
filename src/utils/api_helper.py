"""HTTP wrapper over Playwright APIRequestContext."""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any, Callable, Literal
from urllib.parse import urlencode

from playwright.sync_api import APIRequestContext, APIResponse, Page

HttpMethod = Literal["GET", "POST", "PUT", "DELETE", "PATCH"]
ApiContext = Page | APIRequestContext


@dataclass
class ApiRequestOptions:
  url: str
  method: HttpMethod
  headers: dict[str, str] | None = None
  data: Any = None
  params: dict[str, str] | None = None
  timeout: float | None = None


@dataclass
class RetryOptions:
  condition: Callable[[APIResponse], bool]
  polling_interval: float = 5.0
  retry_count: int = 3


class ApiHelper:
  def __init__(self, context: ApiContext) -> None:
    self._context = context

  def _get_request(self) -> APIRequestContext:
    if isinstance(self._context, Page):
      return self._context.request
    return self._context

  @staticmethod
  def _build_url(url: str, params: dict[str, str] | None = None) -> str:
    if not params:
      return url
    return f"{url}?{urlencode(params)}"

  def call_api(self, options: ApiRequestOptions) -> APIResponse:
    request = self._get_request()
    full_url = self._build_url(options.url, options.params)
    kwargs: dict[str, Any] = {}
    if options.headers:
      kwargs["headers"] = options.headers
    if options.timeout is not None:
      kwargs["timeout"] = options.timeout

    match options.method:
      case "GET":
        return request.get(full_url, **kwargs)
      case "POST":
        return request.post(full_url, data=options.data, **kwargs)
      case "PUT":
        return request.put(full_url, data=options.data, **kwargs)
      case "DELETE":
        return request.delete(full_url, **kwargs)
      case "PATCH":
        return request.patch(full_url, data=options.data, **kwargs)
      case _:
        raise ValueError(f"Unsupported HTTP method: {options.method}")

  def call_api_with_retry(
    self, options: ApiRequestOptions, retry_options: RetryOptions
  ) -> APIResponse:
    last_response: APIResponse | None = None
    for attempt in range(1, retry_options.retry_count + 1):
      last_response = self.call_api(options)
      if retry_options.condition(last_response):
        return last_response
      if attempt < retry_options.retry_count:
        time.sleep(retry_options.polling_interval)
    assert last_response is not None
    return last_response

  def get(
    self, url: str, *, headers: dict[str, str] | None = None, params: dict[str, str] | None = None,
    timeout: float | None = None,
  ) -> APIResponse:
    return self.call_api(
      ApiRequestOptions(url=url, method="GET", headers=headers, params=params, timeout=timeout)
    )

  def post(
    self,
    url: str,
    data: Any = None,
    *,
    headers: dict[str, str] | None = None,
    params: dict[str, str] | None = None,
    timeout: float | None = None,
  ) -> APIResponse:
    return self.call_api(
      ApiRequestOptions(
        url=url, method="POST", headers=headers, data=data, params=params, timeout=timeout
      )
    )

  def put(
    self,
    url: str,
    data: Any = None,
    *,
    headers: dict[str, str] | None = None,
    params: dict[str, str] | None = None,
    timeout: float | None = None,
  ) -> APIResponse:
    return self.call_api(
      ApiRequestOptions(
        url=url, method="PUT", headers=headers, data=data, params=params, timeout=timeout
      )
    )

  def delete(
    self,
    url: str,
    *,
    headers: dict[str, str] | None = None,
    params: dict[str, str] | None = None,
    timeout: float | None = None,
  ) -> APIResponse:
    return self.call_api(
      ApiRequestOptions(url=url, method="DELETE", headers=headers, params=params, timeout=timeout)
    )

  def patch(
    self,
    url: str,
    data: Any = None,
    *,
    headers: dict[str, str] | None = None,
    params: dict[str, str] | None = None,
    timeout: float | None = None,
  ) -> APIResponse:
    return self.call_api(
      ApiRequestOptions(
        url=url, method="PATCH", headers=headers, data=data, params=params, timeout=timeout
      )
    )

  @staticmethod
  def parse_json_response(response: APIResponse) -> Any:
    return response.json()

  @staticmethod
  def is_success(response: APIResponse) -> bool:
    return 200 <= response.status < 300

  @staticmethod
  def is_failure_client(response: APIResponse) -> bool:
    return 400 <= response.status < 500
