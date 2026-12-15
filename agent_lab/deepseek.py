"""Explicit DeepSeek HTTP boundary. No credentials, network, or retries by default."""

from dataclasses import dataclass
import http.client
import json
import math
import re
import socket
import ssl
import time
import urllib.error
import urllib.request

from .protocol import strict_json


# Fixed labels for a rejected completion: which structural rule refused it and
# three bounded observations. Never a response value, tool argument or message text.
PARSE_RULES = ("not_json", "missing_field", "choice_count", "finish_reason", "role", "content_type",
               "reasoning_type", "tool_call_shape", "tool_call_limit", "duplicate_tool_call_id",
               "finish_reason_mismatch", "required_tool_missing", "empty_text", "usage", "identity", "other")
FINISH_REASON_LABELS = ("stop", "tool_calls", "length", "content_filter", "function_call")


def _finish_label(value):
    if not isinstance(value, str):
        return "invalid"
    return value if value in FINISH_REASON_LABELS else "other"


def _valid_completion_check(check):
    return (isinstance(check, dict) and set(check) == {"parse_rule", "finish_reason", "tool_calls", "content_present"}
            and isinstance(check["parse_rule"], str) and check["parse_rule"] in PARSE_RULES
            and (check["finish_reason"] is None or (isinstance(check["finish_reason"], str)
                 and check["finish_reason"] in (*FINISH_REASON_LABELS, "other", "invalid")))
            and (check["tool_calls"] is None or (type(check["tool_calls"]) is int
                 and 0 <= check["tool_calls"] <= DeepSeekHTTP.max_bytes))
            and (check["content_present"] is None or type(check["content_present"]) is bool))


_STREAM_REASONS = frozenset({'no_data', 'missing_done', 'error_event', 'invalid_chunk',
                             'malformed_data', 'byte_limit'})


class ProviderError(Exception):
    """Sanitized protocol or transport failure; never contains HTTP response bodies."""

    def __init__(self, message, *, kind="provider_error", phase="unknown", request_bytes=None,
                 response_bytes=None, duration_seconds=None, http_status=None,
                 request_may_have_been_processed=True, completion_check=None, stream_reason=None, stream_status=None):
        kinds = {"provider_error", "network_disabled", "invalid_request", "http_status", "unexpected_response",
                 "oversized_response", "timeout", "dns", "tls", "connection_closed", "connection_refused",
                 "http_protocol", "transport", "invalid_completion", "invalid_stream"}
        phases = {"unknown", "preflight", "opening", "reading", "parsing"}
        if (not isinstance(kind, str) or kind not in kinds or not isinstance(phase, str) or phase not in phases
                or any(v is not None and (type(v) is not int or v < 0) for v in (request_bytes, response_bytes))
                or (duration_seconds is not None and (type(duration_seconds) not in (int, float)
                    or not math.isfinite(duration_seconds) or duration_seconds < 0))
                or (http_status is not None and (type(http_status) is not int or not 100 <= http_status <= 599))
                or type(request_may_have_been_processed) is not bool
                or (completion_check is not None and (kind != "invalid_completion"
                    or not _valid_completion_check(completion_check)))):
            raise ValueError("Invalid bounded provider diagnostic")
        if stream_reason is not None and (kind != 'invalid_stream' or type(stream_reason) is not str
                                          or stream_reason not in _STREAM_REASONS):
            raise ValueError('Invalid stream diagnostic')
        if stream_status is not None and (stream_reason != 'error_event' or type(stream_status) is not int
                                          or not 400 <= stream_status <= 599):
            raise ValueError('Invalid stream status')
        super().__init__(message)
        self._diagnostic = {"kind": kind, "phase": phase, "request_bytes": request_bytes,
            "response_bytes": response_bytes, "duration_seconds": duration_seconds, "http_status": http_status,
            "request_may_have_been_processed": request_may_have_been_processed, "automatic_retry": False}
        if stream_reason is not None:
            self._diagnostic['stream_reason'] = stream_reason
        if stream_status is not None:
            self._diagnostic['stream_status'] = stream_status
        if completion_check is not None:
            self._diagnostic["completion_check"] = dict(completion_check)

    def diagnostics(self):
        """A data-only copy; no raw reason, URL, header, body or credential."""
        return {key: dict(value) if isinstance(value, dict) else value for key, value in self._diagnostic.items()}


class TruncatedCompletion(ProviderError):
    """A complete response stopped at the output-token limit (finish_reason=length).

    The message and any tool calls are discarded unread; no tool is released.
    Only the provider-reported usage and identity are kept, so the runner can
    count the attempt and decide whether the task may continue.
    Proposed 2026-11-18, pending owner review.
    """

    def __init__(self, usage, response_id, model, *, shape=None, **diagnostics):
        super().__init__("Invalid, incomplete, or unsupported provider completion; no tools released",
                         kind="invalid_completion", phase="parsing", **diagnostics)
        self.usage = dict(usage)
        self.response_id = response_id
        self.model = model
        self.shape = shape or truncation_shape({})


_TOOL_NAME = re.compile(r"[a-z_]{1,64}")
MAX_PARSED_TOOL_CALLS = 64


def reported_reasoning_tokens(usage):
    """The provider's reported hidden-reasoning token count, or None when absent or malformed.

    Measurement only (proposed 2026-11-23): HKGAI reports it under
    usage.completion_tokens_details.reasoning_tokens. It never changes budgets or acceptance.
    """
    details = usage.get("completion_tokens_details") if isinstance(usage, dict) else None
    value = details.get("reasoning_tokens") if isinstance(details, dict) else None
    return value if type(value) is int and value >= 0 else None


def truncation_shape(source, usage=None):
    """Sizes only of a length-stopped message (proposed 2026-11-21, pending owner review).

    Which tool was being written and how many characters each part reached, so the
    notice can name the oversized part. Never text, argument values or reasoning.
    Reasoning is counted from DeepSeek's `reasoning_content` or HKGAI's `reasoning`
    field (2026-11-23 probe: HKGAI returned only `reasoning`, so earlier shapes said 0).
    """
    def chars(value):
        return len(value) if isinstance(value, str) else 0

    calls = source.get("tool_calls") if isinstance(source, dict) else None
    tools = []
    for call in (calls if isinstance(calls, list) else [])[:16]:
        function = call.get("function") if isinstance(call, dict) else None
        name = function.get("name") if isinstance(function, dict) else None
        tools.append({"name": name if isinstance(name, str) and _TOOL_NAME.fullmatch(name) else "unknown",
                      "argument_chars": chars(function.get("arguments")) if isinstance(function, dict) else 0})
    source = source if isinstance(source, dict) else {}
    reasoning = source.get("reasoning_content")
    if not isinstance(reasoning, str):
        reasoning = source.get("reasoning")
    return {"tool_calls": tools, "content_chars": chars(source.get("content")),
            "reasoning_chars": chars(reasoning), "reasoning_tokens": reported_reasoning_tokens(usage)}


def _truncated_identity(data):
    """Strict usage and identity of a length-stopped response, or None if either is unusable."""
    try:
        usage = data["usage"]
        counts = {key: usage[key] for key in ("prompt_tokens", "completion_tokens", "total_tokens")}
        if (any(type(value) is not int or value < 0 for value in counts.values())
                or counts["total_tokens"] != counts["prompt_tokens"] + counts["completion_tokens"]):
            return None
        if any(not isinstance(data[key], str) or not data[key] or len(data[key]) > 256 for key in ("id", "model")):
            return None
    except (KeyError, TypeError):
        return None
    return counts, data["id"], data["model"]


def _transport_kind(error):
    # URLError.reason may be an exception OR an arbitrary string. Never log it.
    for _ in range(3):
        if isinstance(error, urllib.error.URLError) and isinstance(error.reason, BaseException):
            error = error.reason
        else:
            break
    if isinstance(error, TimeoutError): return "timeout"
    if isinstance(error, socket.gaierror): return "dns"
    if isinstance(error, ssl.SSLError): return "tls"
    if isinstance(error, (ConnectionResetError, ConnectionAbortedError, BrokenPipeError,
                          http.client.RemoteDisconnected)): return "connection_closed"
    if isinstance(error, ConnectionRefusedError): return "connection_refused"
    if isinstance(error, http.client.HTTPException): return "http_protocol"
    return "transport"


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class StreamAssemblyError(ValueError):
    """A server-sent event stream that cannot be rebuilt into one strict completion."""

    def __init__(self, message, *, reason='invalid_chunk', status=None):
        super().__init__(message)
        self.reason = reason
        self.status = status


def _stream_status(event):
    """Only explicit HTTP status fields. Provider-specific codes and free text are ambiguous."""
    statuses = set()
    for obj in (event, event.get('error')):
        if not isinstance(obj, dict):
            continue
        for key in ('status', 'status_code', 'http_status'):
            value = obj.get(key)
            if isinstance(value, str) and value.isascii() and value.isdigit() and len(value) == 3:
                value = int(value)
            if type(value) is int and 400 <= value <= 599:
                statuses.add(value)
    return statuses.pop() if len(statuses) == 1 else None


def assemble_stream(lines, *, max_bytes):
    """Rebuild one non-streaming chat completion body from server-sent event lines (proposed 2026-11-23).

    The result goes through the unchanged strict completion parser, so tool-call,
    finish-reason, usage and identity checks are identical to non-streaming replies.
    Read data chunks through [DONE]. An explicit SSE error event invalidates the entire response.
    """
    content, reasoning, calls = [], [], {}
    seen_content = seen_reasoning = False
    identity, model, usage, finish, role = None, None, None, None, None
    size, done = 0, False
    saw_data = error_event = False

    def consistent(previous, value, label):
        if value is None:
            return previous
        if not isinstance(value, str) or not value or (previous is not None and previous != value):
            raise StreamAssemblyError("Conflicting or invalid stream " + label)
        return value

    for raw in lines:
        line = raw.decode("utf-8") if isinstance(raw, bytes) else raw
        line = line.strip()
        if line.startswith("event:") and line[6:].strip() == "error":
            error_event = True
            continue
        if not line.startswith("data:"):
            continue
        saw_data = True
        data = line[5:].strip()
        if error_event and data == "[DONE]":
            raise StreamAssemblyError("Provider stream error", reason="error_event")
        if data == "[DONE]":
            done = True
            break
        try:
            event = strict_json(data.encode("utf-8"))
        except (ValueError, RecursionError):
            raise StreamAssemblyError("Invalid stream data",
                                      reason="error_event" if error_event else "malformed_data") from None
        if error_event or (isinstance(event, dict) and ("error" in event or event.get("type") == "error")):
            raise StreamAssemblyError("Provider stream reported an error", reason="error_event",
                                      status=_stream_status(event) if isinstance(event, dict) else None)
        if not isinstance(event, dict):
            raise StreamAssemblyError("Invalid stream chunk")
        identity = consistent(identity, event.get("id"), "response identity")
        model = consistent(model, event.get("model"), "model identity")
        if event.get("usage") is not None:
            usage = event["usage"]
        choices = event.get("choices", [])
        if not isinstance(choices, list) or len(choices) > 1:
            raise StreamAssemblyError("Unexpected stream choice count")
        for choice in choices:
            delta = choice.get("delta") if isinstance(choice, dict) else None
            if not isinstance(delta, dict):
                raise StreamAssemblyError("Unexpected stream delta")
            if type(choice.get("index", 0)) is not int or choice.get("index", 0) != 0:
                raise StreamAssemblyError("Unexpected stream choice index")
            role = consistent(role, delta.get("role"), "role")
            fragments = delta.get("tool_calls")
            if fragments is None:
                fragments = []
            if not isinstance(fragments, list):
                raise StreamAssemblyError("Unexpected stream tool array")
            if finish is not None and (fragments or any(delta.get(k) for k in
                    ("content", "reasoning", "reasoning_content"))):
                raise StreamAssemblyError("Completion data followed a terminal finish reason")
            for key, parts in (("content", content), ("reasoning", reasoning), ("reasoning_content", reasoning)):
                value = delta.get(key)
                if value is None:
                    continue
                if not isinstance(value, str):
                    raise StreamAssemblyError("Unexpected stream text")
                parts.append(value)
                size += len(value.encode("utf-8"))
                if key == "content":
                    seen_content = True
                else:
                    seen_reasoning = True
            for call in fragments:
                if (not isinstance(call, dict) or type(call.get("index")) is not int
                        or not 0 <= call["index"] < MAX_PARSED_TOOL_CALLS):
                    raise StreamAssemblyError("Unexpected stream tool call")
                entry = calls.setdefault(call["index"], {"id": None, "type": "function",
                                                         "function": {"name": "", "arguments": ""}})
                entry["id"] = consistent(entry["id"], call.get("id"), "tool identity")
                entry["type"] = consistent(entry["type"], call.get("type"), "tool type")
                function = call.get("function")
                if function is None:
                    function = {}
                if not isinstance(function, dict):
                    raise StreamAssemblyError("Unexpected stream tool function")
                for key in ("name", "arguments"):
                    value = function.get(key)
                    if value is not None:
                        if not isinstance(value, str):
                            raise StreamAssemblyError("Unexpected stream tool call")
                        entry["function"][key] += value
                        size += len(value.encode("utf-8"))
            if choice.get("finish_reason") is not None:
                finish = consistent(finish, choice["finish_reason"], "finish reason")
        if size > max_bytes:
            raise StreamAssemblyError("Assembled completion exceeds byte limit", reason="byte_limit")
    if error_event:
        raise StreamAssemblyError("Provider stream error", reason="error_event")
    if not done:
        raise StreamAssemblyError("Incomplete stream", reason="missing_done" if saw_data else "no_data")
    if sorted(calls) != list(range(len(calls))):
        raise StreamAssemblyError("Incomplete stream or tool-call sequence")
    message = {"role": role or "assistant", "content": "".join(content) if seen_content else None}
    if seen_reasoning:
        message["reasoning"] = "".join(reasoning)
    if calls:
        message["tool_calls"] = [calls[index] for index in sorted(calls)]
    body = {"choices": [{"finish_reason": finish, "message": message}]}
    for key, value in (("id", identity), ("model", model), ("usage", usage)):
        if value is not None:
            body[key] = value
    encoded = json.dumps(body, ensure_ascii=False).encode("utf-8")
    if len(encoded) > max_bytes:
        raise StreamAssemblyError("Assembled completion exceeds byte limit", reason="byte_limit")
    return encoded


class DeepSeekHTTP:
    """A trusted application must explicitly authorize network use and supply a key.

    Only the official endpoint is supported; HKGAI uses a separate fixed-host subclass.
    Timeout is a socket-operation timeout, not an end-to-end task deadline.
    With `stream=True` the reply arrives as server-sent events and is rebuilt into
    the same single completion body (proposed 2026-11-23): HKGAI's gateway answered
    504 after about 124 s to non-streaming requests still generating, while a
    streamed 8,192-token reply completed in 139 s.
    """

    endpoint = "https://api.deepseek.com/chat/completions"
    max_bytes = 2 * 1024 * 1024
    max_stream_bytes = 32 * 1024 * 1024

    def __init__(self, api_key, *, allow_network=False, timeout=30, stream=False):
        if type(stream) is not bool:
            raise ProviderError("Streaming selection must be explicit")
        self.stream = stream
        if not isinstance(api_key, str) or not api_key.strip() or any(c.isspace() for c in api_key):
            raise ProviderError("Supply a nonempty API key without whitespace")
        if (type(timeout) not in (int, float) or not math.isfinite(timeout)
                or not 0 < timeout <= 600):
            raise ProviderError("Socket timeout must be between zero and 600 seconds")
        if type(allow_network) is not bool:
            raise ProviderError("Network authorization must be explicit")
        self._api_key = api_key
        self._allowed = allow_network
        self.timeout = timeout

    def __call__(self, payload):
        if not self._allowed:
            raise ProviderError("Network disabled; live calls require an authorized budget", kind="network_disabled",
                                phase="preflight", request_may_have_been_processed=False)
        if not isinstance(payload, bytes) or len(payload) > self.max_bytes:
            raise ProviderError("Invalid or oversized request", kind="invalid_request", phase="preflight",
                                request_may_have_been_processed=False)
        headers = {"Authorization": "Bearer " + self._api_key, "Content-Type": "application/json"}
        if self.stream:
            try:
                body = strict_json(payload)
                if not isinstance(body, dict):
                    raise ValueError()
                body.update(stream=True, stream_options={"include_usage": True})
                payload = json.dumps(body, allow_nan=False).encode("utf-8")
                if len(payload) > self.max_bytes:
                    raise ValueError()
            except ValueError:
                raise ProviderError("Invalid request", kind="invalid_request", phase="preflight",
                                    request_may_have_been_processed=False) from None
            headers["Accept"] = "text/event-stream"
        request = urllib.request.Request(self.endpoint, data=payload, method="POST", headers=headers)
        # No redirects or automatic retries: an interrupted POST may have been charged.
        started = time.monotonic()
        phase, response_bytes, status = "opening", None, None

        def failure(message, kind, **details):
            return ProviderError(message, kind=kind, phase=phase, request_bytes=len(payload),
                response_bytes=response_bytes, duration_seconds=max(0, time.monotonic()-started), http_status=status, **details)

        try:
            opener = urllib.request.build_opener(_NoRedirect())
            with opener.open(request, timeout=self.timeout) as response:
                status = response.status if type(response.status) is int and 100 <= response.status <= 599 else None
                if response.status != 200 or response.geturl() != self.endpoint:
                    raise failure("Unexpected provider HTTP response", "unexpected_response")
                phase = "reading"
                if self.stream:
                    response_bytes = 0

                    def lines():
                        nonlocal response_bytes
                        while True:
                            limit = min(self.max_bytes + 1, self.max_stream_bytes - response_bytes + 1)
                            line = response.readline(limit)
                            if not line:
                                break
                            response_bytes += len(line)
                            if len(line) > self.max_bytes or response_bytes > self.max_stream_bytes:
                                raise StreamAssemblyError("Provider stream exceeds byte limit", reason="byte_limit")
                            yield line
                    try:
                        return assemble_stream(lines(), max_bytes=self.max_bytes)
                    except StreamAssemblyError as error:
                        raise failure("Provider stream could not be assembled; no tools released",
                                      "invalid_stream", stream_reason=error.reason, stream_status=error.status) from None
                    except ValueError:  # Invalid UTF-8. Socket failures propagate separately.
                        raise failure("Malformed stream data; no tools released",
                                      "invalid_stream", stream_reason="malformed_data") from None
                data = response.read(self.max_bytes + 1)
                response_bytes = len(data)
            if len(data) > self.max_bytes:
                raise failure("Provider response exceeds byte limit", "oversized_response")
            return data
        except urllib.error.HTTPError as error:
            status = error.code if type(error.code) is int and 100 <= error.code <= 599 else None
            error.close()
            raise failure(f"Provider HTTP status {status}; no automatic retry", "http_status") from None
        except (OSError, urllib.error.URLError, ValueError, http.client.HTTPException) as error:
            if isinstance(error, http.client.IncompleteRead): response_bytes = len(error.partial)
            raise failure("Provider transport failed; reconcile before retrying", _transport_kind(error)) from None


@dataclass(frozen=True)
class Completion:
    message: dict
    finish_reason: str
    usage: dict
    response_id: str
    model: str
    reasoning_tokens: int | None = None  # Measurement only; budgets use usage["total_tokens"].


class DeepSeekClient:
    """Non-streaming tool protocol, with a caller-supplied transport and model ID.

    Injected transports are for explicit offline tests, never benchmark fallback.
    A final assistant message is a proposal, not trusted completion evidence.
    """

    request_options = {"thinking": {"type": "disabled"}}

    def __init__(self, model, transport, *, max_tokens=2048, tool_choice="auto"):
        if not isinstance(model, str) or not model.strip() or len(model) > 128:
            raise ProviderError("An explicit course-approved model identifier is required")
        if not callable(transport) or type(max_tokens) is not int or not 1 <= max_tokens <= 16384:
            raise ProviderError("Supply a transport and a bounded output token limit")
        if not isinstance(tool_choice, str) or tool_choice not in {"auto", "required"}:
            raise ProviderError("Use explicit auto or required tool selection")
        self.model = model
        self.transport = transport
        self.max_tokens = max_tokens
        self.tool_choice = tool_choice

    def complete(self, messages, *, tools=()):
        if not isinstance(messages, list) or not messages:
            raise ProviderError("Supply a nonempty trusted conversation")
        if self.tool_choice == "required" and not tools:
            raise ProviderError("Required tool selection needs actual tools", kind="invalid_request",
                                phase="preflight", request_may_have_been_processed=False)
        payload = {"model": self.model, "messages": messages, "stream": False,
                   "max_tokens": self.max_tokens, **self.request_options}
        if tools:
            payload.update(tools=list(tools), tool_choice=self.tool_choice)
        try:
            encoded = json.dumps(payload, allow_nan=False).encode("utf-8")
        except (ValueError, TypeError, UnicodeError, RecursionError):
            raise ProviderError("Request is not valid JSON") from None
        if len(encoded) > DeepSeekHTTP.max_bytes:
            raise ProviderError("Request exceeds byte limit")
        raw = self.transport(encoded)
        if not isinstance(raw, bytes) or len(raw) > DeepSeekHTTP.max_bytes:
            raise ProviderError("Invalid or oversized provider response")
        # Each rejection path sets its fixed label first, so an unexpected
        # shape is classified by the rule being checked. Accepted completions
        # and the single sanitized error are unchanged.
        check = {"parse_rule": "other", "finish_reason": None, "tool_calls": None, "content_present": None}
        truncated = None
        try:
            check["parse_rule"] = "not_json"
            data = strict_json(raw)
            check["parse_rule"] = "missing_field"
            choices = data["choices"]
            check["parse_rule"] = "choice_count"
            if not isinstance(choices, list) or len(choices) != 1:
                raise ValueError()
            check["parse_rule"] = "missing_field"
            choice = choices[0]
            reason, source = choice["finish_reason"], choice["message"]
            check["finish_reason"] = _finish_label(reason)
            role, content = source["role"], source.get("content")
            observed_calls = source.get("tool_calls")
            if isinstance(observed_calls, list):
                check["tool_calls"] = len(observed_calls)
            elif observed_calls is None:
                check["tool_calls"] = 0
            if content is None or isinstance(content, str):
                check["content_present"] = bool(content and content.strip())
            check["parse_rule"] = "finish_reason"
            if reason == "length":
                truncated = _truncated_identity(data)
                shape = truncation_shape(source, data.get("usage"))
            if not isinstance(reason, str) or reason not in {"stop", "tool_calls"}:
                raise ValueError()
            check["parse_rule"] = "role"
            if role != "assistant":
                raise ValueError()
            check["parse_rule"] = "content_type"
            message = {"role": "assistant", "content": content}
            if content is not None and not isinstance(content, str):
                raise ValueError()
            check["content_present"] = bool(content and content.strip())
            check["parse_rule"] = "reasoning_type"
            if "reasoning_content" in source:
                if source["reasoning_content"] is not None and not isinstance(source["reasoning_content"], str):
                    raise ValueError()
                message["reasoning_content"] = source["reasoning_content"]
            check["parse_rule"] = "tool_call_shape"
            calls = source.get("tool_calls")
            if calls is None:
                calls = []
            if not isinstance(calls, list):
                raise ValueError()
            check["tool_calls"] = len(calls)
            check["parse_rule"] = "tool_call_limit"
            # Proposed 2026-11-22: above the gateway's 16-call batch limit a reply is refused there with feedback and
            # the task continues; only an absurd count is an invalid completion here. Live Software Task 1: a lead's
            # 18-call reply stopped the whole task.
            if len(calls) > MAX_PARSED_TOOL_CALLS:
                raise ValueError()
            identifiers = set()
            for call in calls:
                check["parse_rule"] = "tool_call_shape"
                if (not isinstance(call, dict) or set(call) != {"id", "type", "function"}
                        or not isinstance(call["id"], str) or not 1 <= len(call["id"]) <= 128
                        or call["type"] != "function"
                        or not isinstance(call["function"], dict)
                        or set(call["function"]) != {"name", "arguments"}
                        or not isinstance(call["function"]["name"], str)
                        or not isinstance(call["function"]["arguments"], str)):
                    raise ValueError()
                check["parse_rule"] = "duplicate_tool_call_id"
                if call["id"] in identifiers:
                    raise ValueError()
                identifiers.add(call["id"])
            check["parse_rule"] = "finish_reason_mismatch"
            if bool(calls) != (reason == "tool_calls"):
                raise ValueError()
            check["parse_rule"] = "required_tool_missing"
            if self.tool_choice == "required" and not calls:
                raise ValueError()
            check["parse_rule"] = "empty_text"
            if calls:
                message["tool_calls"] = calls
            elif not isinstance(message["content"], str) or not message["content"].strip():
                raise ValueError()
            check["parse_rule"] = "usage"
            usage = data["usage"]
            counts = {key: usage[key] for key in ("prompt_tokens", "completion_tokens", "total_tokens")}
            if any(type(value) is not int or value < 0 for value in counts.values()):
                raise ValueError()
            if counts["total_tokens"] != counts["prompt_tokens"] + counts["completion_tokens"]:
                raise ValueError()
            check["parse_rule"] = "identity"
            if any(not isinstance(data[key], str) or not data[key] for key in ("id", "model")):
                raise ValueError()
        except (ValueError, KeyError, TypeError, UnicodeError, RecursionError):
            if truncated is not None:
                raise TruncatedCompletion(*truncated, shape=shape, request_bytes=len(encoded),
                                          response_bytes=len(raw), completion_check=check) from None
            raise ProviderError("Invalid, incomplete, or unsupported provider completion; no tools released",
                kind="invalid_completion", phase="parsing", request_bytes=len(encoded), response_bytes=len(raw),
                completion_check=check) from None
        return Completion(message, reason, counts, data["id"], data["model"],
                          reported_reasoning_tokens(data["usage"]))
