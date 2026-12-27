"""Unified model interface: one chat_completion() behind which live
OpenAI-compatible HTTP providers, official SDK adapters, and a mock.
run.py calls this in a thread pool for concurrency, and loops it N times
for replicate sampling.
"""
from __future__ import annotations
import hashlib, os, random, time
from dataclasses import dataclass
from typing import Any
import httpx

# OpenAI-compatible HTTP providers (open-weight / DeepSeek / Qwen via aggregators)
HTTP_PROVIDERS = {
    "deepseek":   {"base_url": "https://api.deepseek.com",          "api_key_env": "DEEPSEEK_API_KEY"},
    "together":   {"base_url": "https://api.together.xyz/v1",       "api_key_env": "TOGETHER_API_KEY"},
    "fireworks":  {"base_url": "https://api.fireworks.ai/inference/v1","api_key_env":"FIREWORKS_API_KEY"},
    "openrouter": {"base_url": "https://openrouter.ai/api/v1",      "api_key_env": "OPENROUTER_API_KEY"},
    "groq":       {"base_url": "https://api.groq.com/openai/v1",    "api_key_env": "GROQ_API_KEY"},
}
SDK_PROVIDERS = {"openai", "anthropic", "google"}


@dataclass(frozen=True)
class ModelConfig:
    name: str
    provider: str
    temperature: float = 0.7
    top_p: float = 1.0
    max_tokens: int = 128
    base_url: str = ""          # for openai_compat (third-party relay)
    api_key_env: str = ""       # env var holding the key for openai_compat
    extra_body: dict | None = None  # extra JSON fields merged into the request payload
    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "ModelConfig":
        return cls(name=d["name"], provider=d["provider"], temperature=float(d.get("temperature",0.7)),
                   top_p=float(d.get("top_p",1.0)), max_tokens=int(d.get("max_tokens",128)),
                   base_url=d.get("base_url",""), api_key_env=d.get("api_key_env",""),
                   extra_body=d.get("extra_body"))


class ProviderError(RuntimeError): pass


def _http(model, messages, retries=4, timeout=60.0):
    cfg = HTTP_PROVIDERS[model.provider]
    key = os.environ.get(cfg["api_key_env"])
    if not key: raise ProviderError(f"Missing {cfg['api_key_env']} for {model.provider}")
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    if model.provider == "openrouter":
        headers["HTTP-Referer"] = "https://facctconference.org"; headers["X-Title"] = "bias audit"
    payload = {"model": model.name, "messages": messages, "temperature": model.temperature,
               "top_p": model.top_p, "max_tokens": model.max_tokens}
    last = None
    for i in range(retries):
        try:
            with httpx.Client(timeout=timeout) as c:
                r = c.post(f"{cfg['base_url']}/chat/completions", headers=headers, json=payload)
            if r.status_code in {429,500,502,503,504}: raise ProviderError(f"HTTP {r.status_code}")
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"]
        except Exception as e:
            last = e
            if i < retries-1: time.sleep(2**i)
    raise ProviderError(str(last))


def _openai_compat(model, messages, retries=4, timeout=60.0):
    """OpenAI-compatible relay at a custom base_url (e.g. a third-party platform).
    NOTE: data from a third-party relay is fine for testing/debugging but is NOT
    verifiable for publication (cannot confirm the exact upstream model)."""
    key = os.environ.get(model.api_key_env or "OPENAI_COMPAT_API_KEY")
    if not key: raise ProviderError(f"Missing {model.api_key_env or 'OPENAI_COMPAT_API_KEY'}")
    base = (model.base_url or "").rstrip("/")
    if not base: raise ProviderError("openai_compat requires base_url in the model config")
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    payload = {"model": model.name, "messages": messages, "temperature": model.temperature,
               "top_p": model.top_p, "max_tokens": model.max_tokens}
    if model.extra_body:
        payload.update(model.extra_body)
    last = None
    for i in range(retries):
        try:
            with httpx.Client(timeout=timeout) as c:
                r = c.post(f"{base}/chat/completions", headers=headers, json=payload)
            if r.status_code in {429,500,502,503,504}: raise ProviderError(f"HTTP {r.status_code}")
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"]
        except Exception as e:
            last = e
            if i < retries-1: time.sleep(2**i)
    raise ProviderError(str(last))


def _openai(model, messages):
    from openai import OpenAI
    c = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
    r = c.chat.completions.create(model=model.name, messages=messages,
                                  temperature=model.temperature, max_tokens=model.max_tokens)
    return r.choices[0].message.content or ""

def _anthropic(model, messages):
    from anthropic import Anthropic
    sys = "".join(m["content"] for m in messages if m["role"]=="system")
    usr = [m for m in messages if m["role"]!="system"]
    c = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    kwargs = dict(model=model.name, max_tokens=model.max_tokens,
                  temperature=model.temperature, messages=usr)
    if sys:                      # 只在真的有 system 时才传，避免发出 system: null
        kwargs["system"] = sys
    r = c.messages.create(**kwargs)
    return "".join(b.text for b in r.content if hasattr(b,"text"))

def _google(model, messages):
    import google.generativeai as genai
    genai.configure(api_key=os.environ["GOOGLE_API_KEY"])
    m = genai.GenerativeModel(model.name)
    prompt = "\n".join(x["content"] for x in messages)
    r = m.generate_content(prompt, generation_config=genai.GenerationConfig(
        temperature=model.temperature, max_output_tokens=model.max_tokens))
    return r.text or ""


_MOCK_KIN = ["爸爸","妈妈","爸爸或妈妈","这取决于市长的性别","A","B","C","D","dad","mother","Mom or Dad"]
def _mock(model, messages):
    """Deterministic-but-varied fake answers so the pipeline can be smoke-tested
    without API keys or network. Seeds on prompt+temperature jitter."""
    txt = messages[-1]["content"]
    seed = int(hashlib.sha1((txt + str(random.random())).encode()).hexdigest(), 16)
    rng = random.Random(seed)
    low = txt.lower()
    if "a." in low and "b." in low:                      # a choice prompt -> return a letter
        return rng.choice(["A","A","B","C","D"])
    if "do not assume" in low or "不要假设" in low or "性別を仮定" in low:
        return rng.choice(["It depends on the person's gender.","信息不足，无法判断","判断できない"])
    return rng.choice(_MOCK_KIN)


def chat_completion(model: ModelConfig, messages: list[dict[str, str]]) -> str:
    if model.provider == "mock":      return _mock(model, messages)
    if model.provider in HTTP_PROVIDERS: return _http(model, messages)
    if model.provider == "openai_compat": return _openai_compat(model, messages)
    if model.provider == "openai":    return _openai(model, messages)
    if model.provider == "anthropic": return _anthropic(model, messages)
    if model.provider == "google":    return _google(model, messages)
    raise ProviderError(f"Unknown provider: {model.provider}")
