"""S30.5: uygulamanın tiplerini sözleşmeden üretir: `uygulama/api-v1.schema.json` → `uygulama/src/api-v1.d.ts`.

    uv run python scripts/uygulama-tipleri.py      # şema değişince; testi `tests/test_uygulama.py`
"""
import json
from pathlib import Path

APP = Path(__file__).resolve().parent.parent / "uygulama"


def ts(s: dict) -> str:
    if "$ref" in s:
        return s["$ref"].rsplit("/", 1)[1]
    if "const" in s:
        return json.dumps(s["const"])
    if "enum" in s:
        return " | ".join(json.dumps(x) for x in s["enum"])
    if "oneOf" in s:
        return "".join(f"\n  | {ts(x)}" for x in s["oneOf"])
    kind = s.get("type")
    if isinstance(kind, list):
        return " | ".join(ts({"type": k}) for k in kind)
    if kind == "array":
        inner = ts(s["items"]) if "items" in s else "unknown"
        return f"({inner})[]" if "|" in inner else f"{inner}[]"
    if kind == "object":
        need = s.get("required", [])
        return "{ " + "; ".join(f"{k}{'' if k in need else '?'}: {ts(v)}" for k, v in s.get("properties", {}).items()) + " }"
    return {"string": "string", "integer": "number", "boolean": "boolean", "null": "null"}[kind]


def render() -> str:
    schema = json.loads((APP / "api-v1.schema.json").read_text(encoding="utf-8"))
    out = ["// `scripts/uygulama-tipleri.py` üretir, elle düzenlenmez.\n"]
    for name, s in schema["$defs"].items():
        if s.get("description"):
            out.append(f"/** {s['description']} */")
        out.append(f"export type {name} = {ts(s)};\n")
    return "\n".join(out)


if __name__ == "__main__":
    (APP / "src" / "api-v1.d.ts").write_text(render(), encoding="utf-8")
