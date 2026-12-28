"""D17.5: sohbetin modelini başka sağlayıcılarla denemek (kullanıcının kararı, 2026-12-05).

Sohbet Anthropic'in Messages API'siyle yazılıdır (`sohbet.Chat._loop`: `client.messages.stream(**params)`, cevabın
blokları `text` / `tool_use`, `stop_reason`, `usage`). Öbür sağlayıcılar aynı arayüzün arkasına konur, sohbetin kodu
değişmez. Sağlayıcı modelin adından seçilir (`SOHBET_MODEL`):

- `claude-*`: Anthropic (`ANTHROPIC_API_KEY`).
- `deepseek-*` (`deepseek-flash`, `deepseek-v4-pro`): DeepSeek'in Anthropic uyumlu adresi, aynı SDK
  (`DEEPSEEK_API_KEY`). `cache_control` yok sayılır (DeepSeek önbelleği kendisi tutar), `output_config.effort` geçer.
- `gpt-*` (`gpt-6-luna`): OpenAI Responses API, `OpenAIClient` uyarlayıcısı (`OPENAI_API_KEY`; OpenAI SDK'sı yok,
  Anthropic SDK'sının `httpx2`'si). Chat Completions değil: orada `gpt-6-luna` araçla düşünme çabasını birlikte
  kabul etmiyor (2026-12-05). Anthropic biçimindeki sistem talimatı (`instructions`), araçlar ve mesajlar (araç
  çağrıları `function_call`, sonuçları `function_call_output`) çevrilir; akış aynı olaylara (`text`) ve aynı son
  mesaja döner. Çaba `reasoning.effort`'a gider. `store: false`: modelin düşünme kaydı şifreli döner
  (`reasoning.encrypted_content`), son mesajda `openai_item` bloğu olarak durur ve sonraki turda geri verilir.
- `or-*` (D17.7, 2026-12-06): aynı DeepSeek Flash (`deepseek/deepseek-v4.1-flash-1017`) OpenRouter'ın Anthropic
  uyumlu adresinden, üçüncü taraf barındırıcılarda (`OPENROUTER_API_KEY`). `OpenRouterClient` model adını çevirir,
  sağlayıcı tercihini ekler: yalnız `OPENROUTER`'daki uçlar (Çin dışı, fp8; fp4 ve
  `flex` katmanı yok), sıra sabit (önbellek aynı uçta kalsın), `zdr` (istemi saklamayan uç; DeepSeek'in kendisi bu
  süzgeçten geçmez). Tek uçlu adlar ölçüm içindir, yedeğe düşmez. Önbellek kendiliğindendir, `input_tokens`
  önbellekten okunanı saymaz (Anthropic'teki gibi). Fiyata OpenRouter'ın kredi komisyonu eklenir (`OPENROUTER_FEE`).
  `or-haiku` (B25, 2026-12-27): Arapçanın Türkçesi (`tercume.py`) için Haiku 5.5, metni saklamayan iki uçtan (Google
  Vertex, yedeği Amazon Bedrock). Sunucuda artık Anthropic anahtarı kullanılmaz.

**Okuyucunun sorusu yalnız gizlilik sayfalarının saydığı sağlayıcıya gider** (`sohbet.SERVE_PROVIDERS`: Anthropic ve
OpenRouter; D17.8, kullanıcının kararı 2026-12-06: sohbetin varsayılanı `or-flash`). Başka sağlayıcı varsayılan
olursa sohbetin ve çatının gizlilik sayfaları değişmelidir (CLAUDE.md); DeepSeek'in kendisi veriyi Çin'de saklar.
Öbür modeller iki yerde kullanılır: yerel ölçüm (`sohbet dene`, `olc`, `sor`; `SOHBET_MODEL`) ve A7'de izinli hesabın
kendi seçimi (`SOHBET_MODEL_SECEN`, `sohbet.CHOOSABLE`; kullanıcının kararı, 2026-12-28: yalnız kendi hesabı). Arapçanın Türkçesi (`tercume.py`) kendi modelinin istemcisindedir.

Fiyatlar `sohbet.PRICES`'tadır (sağlayıcıların sayfalarından, 2026-12-05); DeepSeek'in yoğun saatinde iki katı.
"""

import json
import os
from types import SimpleNamespace

DEEPSEEK_URL = "https://api.deepseek.com/anthropic"
OPENAI_URL = "https://api.openai.com/v1/responses"
KEYS = {"anthropic": "ANTHROPIC_API_KEY", "deepseek": "DEEPSEEK_API_KEY", "openai": "OPENAI_API_KEY",
        "openrouter": "OPENROUTER_API_KEY"}


OPENROUTER_URL = "https://openrouter.ai/api"
# D17.7: DeepSeek Flash'ın ölçülen sürümü (`deepseek-flash` = 1017) OpenRouter'da üçüncü taraf barındırıcılarla;
# yalnız listelenen uçlar (Çin dışı, fp8), istem saklamayanlar (`zdr`), sıra önbellek için sabit
OPENROUTER_SLUG = "deepseek/deepseek-v4.1-flash-1017"
# Ölçüm (2026-12-06): DeepInfra birincil, Pareto (fp8, ABD) yedek. Cloudflare'in hassasiyeti bildirilmemiş, Cohere ve
# Tenstorrent yavaş (medyan ≈100 sn); Çin uçları (Baidu, StreamLake) `zdr`'den geçmiyor, ucuz da değil (Baidu'da
# önbellek %71 tuttu, maliyet DeepSeek'in kendisini aştı)
OPENROUTER = {"or-flash": ("deepinfra/fp8", "pareto-inference/fp8"),
              "or-flash-deepinfra": ("deepinfra/fp8",), "or-flash-pareto": ("pareto-inference/fp8",),
              "or-flash-cohere": ("cohere/fp8",), "or-flash-cloudflare": ("cloudflare",),
              "or-flash-tenstorrent": ("tenstorrent/fp8",),
              "or-haiku": ("google-vertex/global", "amazon-bedrock"),
              # A7 (2026-12-28): ölçüm; `sohbet.CHOOSABLE`'dakileri yalnız izinli hesap seçer, okuyucuya açılmadı
              "or-neon": ("google-vertex/global",), "or-hydrogen": ("google-vertex/global",), "or-terra": ("openai",),
              "or-kimi": ("deepinfra/bf16",), "or-qwen": ("fireworks", "modal"), "or-gemini-flash": ("google-vertex/global",),
              "or-mistral": ("mistral/zdr",), "or-helium": ("google-vertex/global",), "or-sonnet": ("google-vertex/global",),
              "or-glm": ("baseten/fp8", "parasail/fp8"), "or-mistral5": ("mistral/zdr",),
              "or-flash-1214": ("deepinfra/fp8", "pareto-inference/fp8"), "or-sol": ("openai",)}
OPENROUTER_SLUGS = {"or-haiku": "anthropic/claude-haiku-5.5", "or-neon": "google/gemini-4-neon",      # öbürleri `OPENROUTER_SLUG`
                    "or-hydrogen": "google/gemini-4-hydrogen", "or-terra": "openai/gpt-6.1-terra",
                    "or-kimi": "moonshotai/kimi-k3.1-pro", "or-qwen": "qwen/qwen3.8-2.4t-a95b",
                    "or-gemini-flash": "google/gemini-3.8-flash", "or-mistral": "mistralai/mistral-large-4-0",
                    "or-helium": "google/gemini-helium", "or-sonnet": "anthropic/claude-sonnet-5.6", "or-glm": "z-ai/glm-5.4",
                    "or-mistral5": "mistralai/mistral-5-flash", "or-flash-1214": "deepseek/deepseek-v4.1-flash-1214",
                    "or-sol": "openai/gpt-6.2-sol"}


def provider(model: str) -> str:
    if model.startswith("or-"):
        return "openrouter"
    if model.startswith("deepseek-"):
        return "deepseek"
    if model.startswith(("gpt-", "o3", "o4")):
        return "openai"
    return "anthropic"


def client(model: str, timeout: dict):
    """Modelin sağlayıcısına göre `messages.stream` taşıyan istemci."""
    name = provider(model)
    key = os.environ.get(KEYS[name])
    if not key:
        raise SystemExit(f"{KEYS[name]} yok (.env); model {model}")
    if name == "openai":
        return OpenAIClient(key, timeout)
    import anthropic
    limits = anthropic.Timeout(timeout["total"], read=timeout["read"], connect=timeout["connect"])
    if name == "deepseek":
        return anthropic.AsyncAnthropic(api_key=key, base_url=DEEPSEEK_URL, timeout=limits)
    if name == "openrouter":
        return OpenRouterClient(anthropic.AsyncAnthropic(api_key=key, base_url=OPENROUTER_URL, timeout=limits))
    return anthropic.AsyncAnthropic(timeout=limits)


class OpenRouterClient:
    """D17.7: OpenRouter'ın Anthropic uyumlu adresi; model adı OpenRouter'ınkine çevrilir, sağlayıcı tercihi eklenir."""

    def __init__(self, inner):
        self.inner = inner
        self.messages = SimpleNamespace(stream=self._stream, create=self._create)

    def _stream(self, **params):
        return self.inner.messages.stream(**self._params(params))

    def _create(self, **params):
        return self.inner.messages.create(**self._params(params))

    @staticmethod
    def _params(params: dict) -> dict:
        endpoints = OPENROUTER[params["model"]]
        prefs = {"order": list(endpoints), "only": list(endpoints), "allow_fallbacks": len(endpoints) > 1,
                 "zdr": True}
        return {**params, "model": OPENROUTER_SLUGS.get(params["model"], OPENROUTER_SLUG),
                "extra_body": {**params.get("extra_body", {}), "provider": prefs}}


# ---------------------------------------------------------------- OpenAI uyarlayıcısı (Responses API)

def _get(block, key, default=None):
    return block.get(key, default) if isinstance(block, dict) else getattr(block, key, default)


def _text(content) -> str:
    if isinstance(content, str):
        return content
    return "".join(_get(b, "text", "") or "" for b in content or () if _get(b, "type") == "text")


def to_openai(system, messages: list, tools: list) -> tuple[str, list, list]:
    """Anthropic biçimi -> Responses API'nin `instructions`, `input` ve `tools`'u."""
    items = []
    for m in messages:
        role, content = m["role"], m["content"]
        if isinstance(content, str):
            items.append({"role": role, "content": content})
            continue
        if role == "assistant":
            for b in content:                    # sıra korunur: düşünme, metin, araç çağrıları
                kind = _get(b, "type")
                if kind == "openai_item":
                    items.append(_get(b, "item"))
                elif kind == "text" and _get(b, "text"):
                    items.append({"role": "assistant", "content": _get(b, "text")})
                elif kind == "tool_use":
                    items.append({"type": "function_call", "call_id": _get(b, "id"), "name": _get(b, "name"),
                                  "arguments": json.dumps(_get(b, "input") or {}, ensure_ascii=False)})
            continue
        texts = []
        for b in content:            # kullanıcı: araç sonuçları ve metin
            if _get(b, "type") == "tool_result":
                result = _get(b, "content")
                result = result if isinstance(result, str) else _text(result)
                if _get(b, "is_error"):
                    result = "Error: " + result
                items.append({"type": "function_call_output", "call_id": _get(b, "tool_use_id"), "output": result})
            elif _get(b, "type") == "text":
                texts.append(_get(b, "text"))
        if texts:
            items.append({"role": "user", "content": "\n\n".join(texts)})
    functions = [{"type": "function", "name": t["name"], "description": t.get("description", ""),
                  "parameters": t["input_schema"]} for t in tools]
    return (system if isinstance(system, str) else _text(system)), items, functions


class _Stream:
    def __init__(self, owner: "OpenAIClient", params: dict):
        self.owner, self.params = owner, params
        self.items, self.response = [], {}

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

    async def __aiter__(self):
        import anthropic
        try:
            import httpx2 as httpx        # Anthropic SDK'sının HTTP kütüphanesi (2.x)
        except ImportError:
            import httpx
        p = self.params
        instructions, items, tools = to_openai(p.get("system", ""), p["messages"], p.get("tools") or [])
        body = {"model": p["model"], "instructions": instructions, "input": items, "stream": True, "store": False,
                "include": ["reasoning.encrypted_content"], "max_output_tokens": p.get("max_tokens", 16000)}
        if tools:
            body["tools"] = tools
        if effort := (p.get("output_config") or {}).get("effort"):
            body["reasoning"] = {"effort": effort}
        t = self.owner.timeout
        limits = httpx.Timeout(t["total"], read=t["read"], connect=t["connect"])
        headers = {"Authorization": f"Bearer {self.owner.key}"}
        try:
            async with httpx.AsyncClient(timeout=limits) as http:
                async with http.stream("POST", OPENAI_URL, json=body, headers=headers) as response:
                    if response.status_code >= 400:
                        detail = (await response.aread()).decode("utf-8", "replace")[:1000]
                        raise RuntimeError(f"OpenAI {response.status_code}: {detail}")
                    async for line in response.aiter_lines():
                        if not line.startswith("data: "):
                            continue
                        event = json.loads(line[6:])
                        kind = event.get("type", "")
                        if kind == "response.output_text.delta" and event.get("delta"):
                            yield SimpleNamespace(type="text", text=event["delta"])
                        elif kind == "response.output_item.done":
                            self.items.append(event["item"])
                        elif kind in ("response.completed", "response.incomplete"):
                            self.response = event.get("response") or {}
                        elif kind in ("response.failed", "error"):
                            raise RuntimeError(f"OpenAI: {json.dumps(event, ensure_ascii=False)[:1000]}")
        except httpx.TransportError as error:        # sohbetin yeniden deneme kuralı Anthropic'in hatasını tanır
            raise anthropic.APIConnectionError(request=httpx.Request("POST", OPENAI_URL)) from error

    async def get_final_message(self):
        content, calls = [], False
        for item in self.items:
            kind = item.get("type")
            if kind == "reasoning":
                content.append(SimpleNamespace(type="openai_item", item=item))
            elif kind == "message":
                text = "".join(c.get("text", "") for c in item.get("content") or ()
                               if c.get("type") == "output_text")
                refusal = any(c.get("type") == "refusal" for c in item.get("content") or ())
                if refusal and not text:
                    return SimpleNamespace(content=content, stop_reason="refusal", usage=self._usage())
                if text:
                    content.append(SimpleNamespace(type="text", text=text))
            elif kind == "function_call":
                calls = True
                try:
                    args = json.loads(item.get("arguments") or "{}")
                except json.JSONDecodeError:
                    args = {}
                content.append(SimpleNamespace(type="tool_use", id=item.get("call_id"), name=item.get("name"),
                                               input=args))
        reason = (self.response.get("incomplete_details") or {}).get("reason")
        stop = ("tool_use" if calls else "max_tokens" if reason == "max_output_tokens"
                else "refusal" if reason == "content_filter" else "end_turn")
        return SimpleNamespace(content=content, stop_reason=stop, usage=self._usage())

    def _usage(self):
        u = self.response.get("usage") or {}
        cached = (u.get("input_tokens_details") or {}).get("cached_tokens") or 0
        return SimpleNamespace(input_tokens=(u.get("input_tokens") or 0) - cached,
                               output_tokens=u.get("output_tokens") or 0,
                               cache_read_input_tokens=cached, cache_creation_input_tokens=0)


class OpenAIClient:
    """`client.messages.stream(**params)` arayüzüyle OpenAI Responses API (yalnız sohbetin kullandığı kısım)."""

    def __init__(self, key: str, timeout: dict):
        self.key, self.timeout = key, timeout
        self.messages = SimpleNamespace(stream=lambda **params: _Stream(self, params))
