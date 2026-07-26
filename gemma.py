"""Thin Ollama client for Gemma 4, with schema-constrained JSON output.

Reported landmine (Ollama #15260): think=false silently disables the `format`
JSON-schema constraint on gemma4. Verified on our Ollama 0.32.4 and it does NOT
bite -- `format` is still honoured with think=false, so we send both: schema
constrained AND ~9x faster on this CPU box. Every response is still validated
against the schema here before a caller writes it to the learner profile. If you
upgrade Ollama, re-run test_gemma.py before trusting that combination again.
"""
import os
import json
import base64
import logging
from typing import Any

import requests

logger = logging.getLogger(__name__)

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
MODEL = os.environ.get("GEMMA_MODEL", "gemma4:e4b")        # swap to gemma4:e2b if slow
REQUEST_TIMEOUT = int(os.environ.get("GEMMA_TIMEOUT", "180"))


class ModelServiceError(RuntimeError):
    """Stable internal error raised when Ollama cannot provide a valid result."""

    def __init__(self, reason: str):
        super().__init__("Model service request failed")
        self.reason = reason


def _validate_json_schema(value: Any, schema: dict[str, Any]) -> None:
    """Validate the flat JSON schemas used by this demo.

    Ollama constrains decoding with the schema, but callers must still validate
    the parsed response before writing model output into the learner profile.
    """
    if schema.get("type") != "object" or not isinstance(value, dict):
        raise ValueError("Response must be a JSON object")

    for key in schema.get("required", []):
        if key not in value:
            raise ValueError(f"Response is missing required field: {key}")

    python_types: dict[str, type[Any] | tuple[type[Any], ...]] = {
        "string": str,
        "number": (int, float),
        "boolean": bool,
    }
    for key, field_schema in schema.get("properties", {}).items():
        if key not in value:
            continue
        expected_name = field_schema.get("type")
        expected_type = python_types.get(expected_name)
        field_value = value[key]
        if expected_type is not None and (
            not isinstance(field_value, expected_type)
            or (expected_name == "number" and isinstance(field_value, bool))
        ):
            raise ValueError(f"Response field {key!r} must be {expected_name}")
        allowed_values = field_schema.get("enum")
        if allowed_values is not None and field_value not in allowed_values:
            raise ValueError(f"Response field {key!r} is outside its allowed values")


NUM_PREDICT = int(os.environ.get("GEMMA_NUM_PREDICT", "200"))

# Ollama evicts an idle model after 5 minutes by default. Reloading gemma4 from
# disk on this box costs ~23s (measured: same call 27.5s cold vs 4.3s warm), so a
# five-minute lull before the judges arrive would put that stall in the middle of
# the demo. Pin the model in RAM for the length of the event instead.
KEEP_ALIVE = os.environ.get("GEMMA_KEEP_ALIVE", "8h")


def chat_json(
    messages: list[dict[str, Any]],
    schema: dict[str, Any],
    model: str | None = None,
    temperature: float = 0.0,
    retries: int = 2,
    num_predict: int | None = None,
) -> dict[str, Any]:
    """Call Ollama /api/chat with a JSON schema and return parsed dict.

    `messages` is a standard chat list. For a multimodal message, add an
    "images" key holding a list of base64 strings (see image_message()).
    Retries on malformed JSON before giving up.

    SPEED: this box is 4-OCPU CPU-only (~8 tok/s). Gemma 4's thinking mode spends
    ~650 tokens reasoning before answering => ~95s/call. We set think=false and
    cap num_predict, which drops text calls to ~7s and vision to ~11s. Contrary to
    Ollama #15260, on 0.32.4 `format` IS still honored with think=false (verified),
    so we keep both -- fast AND schema-constrained.
    """
    payload = {
        "model": model or MODEL,
        "messages": messages,
        "format": schema,          # JSON schema -> constrained decoding
        "stream": False,
        "think": False,            # kills ~650 thinking tokens; ~9x faster on CPU
        "keep_alive": KEEP_ALIVE,  # stops a mid-demo idle eviction (~23s reload)
        "options": {
            "temperature": temperature,
            "num_predict": num_predict or NUM_PREDICT,
        },
    }
    last_err: Exception | None = None
    for _ in range(retries + 1):
        try:
            r = requests.post(f"{OLLAMA_URL}/api/chat", json=payload, timeout=REQUEST_TIMEOUT)
            r.raise_for_status()
        except requests.Timeout as e:
            raise ModelServiceError("timeout") from e
        except requests.ConnectionError as e:
            raise ModelServiceError("connection") from e
        except requests.HTTPError as e:
            raise ModelServiceError("upstream_status") from e
        except requests.RequestException as e:
            raise ModelServiceError("request") from e

        try:
            envelope = r.json()
            content = envelope["message"]["content"]
            if not isinstance(content, str):
                raise ValueError("Model response content must be a string")
            result = json.loads(content)
            _validate_json_schema(result, schema)
            return result
        except (requests.JSONDecodeError, json.JSONDecodeError, KeyError, TypeError, ValueError) as e:
            last_err = e
            continue
    raise ModelServiceError("invalid_response") from last_err


def chat_tool_call(
    messages: list[dict[str, Any]],
    tools: list[dict[str, Any]],
    model: str | None = None,
    temperature: float = 0.0,
    retries: int = 1,
    num_predict: int | None = None,
) -> tuple[str, dict[str, Any]] | None:
    """Call Ollama with NATIVE tools; return (tool_name, arguments) or None.

    This is the same bargain as the rest of the app: the model chooses WHICH
    verified capability to run and fills its arguments from our enums, and it is
    never asked to produce the maths. The difference from chat_json() is that the
    choice is a real tool call rather than a classification we then switch on.

    Measured on this box with think=false: 12-14s per decision, and 4/4 correct
    tool selection across "ready to work", "overwhelmed", "wants reassurance" and
    "names a topic" (probe_tools.py). Ollama returns arguments already parsed as
    an object: message.tool_calls[0].function.{name,arguments}.

    Returns None when the model replies in prose instead of calling a tool, so
    the caller can fall back to a deterministic default rather than guess at
    what it meant.
    """
    # `format` is deliberately absent: a JSON-schema constraint and native tools
    # are mutually exclusive on Ollama. The tool's own parameters schema is the
    # constraint here, and we re-validate the arguments against it below anyway
    # -- constrained decoding is not a substitute for validating what arrives.
    payload = {
        "model": model or MODEL,
        "messages": messages,
        "tools": tools,
        "stream": False,
        "think": False,
        "keep_alive": KEEP_ALIVE,
        "options": {
            "temperature": temperature,
            "num_predict": num_predict or NUM_PREDICT,
        },
    }
    by_name = {
        t["function"]["name"]: t["function"].get("parameters", {})
        for t in tools
        if isinstance(t.get("function"), dict) and t["function"].get("name")
    }

    last_err: Exception | None = None
    for _ in range(retries + 1):
        try:
            r = requests.post(f"{OLLAMA_URL}/api/chat", json=payload, timeout=REQUEST_TIMEOUT)
            r.raise_for_status()
        except requests.Timeout as e:
            raise ModelServiceError("timeout") from e
        except requests.ConnectionError as e:
            raise ModelServiceError("connection") from e
        except requests.HTTPError as e:
            raise ModelServiceError("upstream_status") from e
        except requests.RequestException as e:
            raise ModelServiceError("request") from e

        try:
            message = r.json()["message"]
            calls = message.get("tool_calls") or []
            if not calls:
                # Prose instead of a call. Not an error -- the caller has a
                # deterministic default, which is a better demo than a retry
                # loop costing another 13s.
                return None
            fn = calls[0].get("function") or {}
            name = fn.get("name")
            if name not in by_name:
                raise ValueError(f"Model called an unknown tool: {name!r}")
            # Older Ollama builds hand back a JSON string here; 0.32.4 gives an
            # object. Accept either rather than depending on the build.
            args = fn.get("arguments", fn.get("args", {}))
            if isinstance(args, str):
                args = json.loads(args or "{}")
            if not isinstance(args, dict):
                raise ValueError("Tool arguments must be a JSON object")
            _validate_json_schema(args, {"type": "object", **by_name[name]})
            return name, args
        except (requests.JSONDecodeError, json.JSONDecodeError, KeyError, TypeError, ValueError) as e:
            last_err = e
            continue
    raise ModelServiceError("invalid_tool_call") from last_err


def image_message(text: str, image_bytes: bytes) -> dict[str, Any]:
    """Build a multimodal user message from raw image bytes."""
    return {
        "role": "user",
        "content": text,
        "images": [base64.b64encode(image_bytes).decode("ascii")],
    }


def warm(model: str | None = None) -> bool:
    """Load the model into RAM ahead of the first real request.

    Ollama loads a model lazily, so without this the first call after a service
    restart pays the ~23s load. Sending an empty message list loads the weights
    without generating anything. Never raises -- a cold start is a slow demo, but
    a crashed app is no demo.
    """
    try:
        r = requests.post(
            f"{OLLAMA_URL}/api/chat",
            json={"model": model or MODEL, "messages": [], "keep_alive": KEEP_ALIVE},
            timeout=REQUEST_TIMEOUT,
        )
        return r.ok
    except Exception:  # noqa: BLE001
        logger.warning("Ollama warm-up failed", exc_info=True)
        return False


def health() -> tuple[bool, dict[str, Any]]:
    """Return (ok, detail) for a quick model warmth check."""
    try:
        v = requests.get(f"{OLLAMA_URL}/api/version", timeout=5).json()
        tags = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5).json()
        names = [m["name"] for m in tags.get("models", [])]
        model_ready = MODEL in names
        return model_ready, {
            "ollama": v.get("version"),
            "models": names,
            "using": MODEL,
            "model_ready": model_ready,
        }
    except Exception:  # noqa: BLE001
        logger.warning("Ollama health check failed", exc_info=True)
        return False, {"error": "Model health check failed"}
