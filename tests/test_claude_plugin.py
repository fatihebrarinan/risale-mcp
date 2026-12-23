"""Claude eklentisi (S4.7): kaynaklar üretilebiliyor mu, proje talimatı değişince eklenti geride kalıyor mu."""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("claude_plugin", ROOT / "scripts" / "claude-plugin.py")
plugin = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(plugin)


def test_files_build_and_validate():
    files = plugin.files()            # yer tutucular, üst bilgi, README ve boyutlar validate() ile denetlenir
    main = files["skills/risale-library/SKILL.md"].decode()
    assert "Answer every question about the Risale-i Nur with the tools of the Risale-i Nur Library connector." in main
    assert "### Citations and quotations" in main
    servers = json.loads(files[".mcp.json"])["mcpServers"]
    assert set(servers) == set(plugin.SERVERS)
    assert all(s["type"] == "http" and s["url"].startswith("https://") for s in servers.values())


def test_skill_names_are_unique_and_referenced():
    files = plugin.files()
    skills = {p.split("/")[1] for p in files if p.startswith("skills/")}
    readme = files["README.md"].decode()
    assert all(f"`{s}`" in readme for s in skills), "README her skill'i anmalı"
    for prompt in json.loads(plugin.PROMPTS.read_text()):
        assert set(prompt["expect"]) <= skills


def test_policy_words_are_caught():
    """Dizinin denetimi (2026-12-23) kurulum adımını ve skill'deki web adresini reddetti: ikisi de burada yakalanır."""
    for text in ("/plugin install x", "npm run", "see .mcp.json", "<https://a.b>", "use --flag"):
        assert plugin.FLAGGED.search(text), text
    assert plugin.ADDRESS.search("risaleoku.com's dictionary")
    assert not plugin.FLAGGED.search("Call `cite` once, with `first` set to the next number.")


def test_listings_agree_with_the_libraries():
    """Dizindeki tanıtımlar kütüphanenin gerisinde kalmıştı (Klasik 5 eser diyordu, 26 vardı)."""
    from risale_mcp.catalog import klasik, tefsir
    words = {15: ("Fourteen", "one in Turkish"), 26: ("Twenty-six",)}
    for package, works in (("tefsir", tefsir.TEFSIR_WORKS), ("klasik", klasik.KLASIK_WORKS)):
        text = json.loads((ROOT / f"packaging/chatgpt-{package}/plugin.json").read_text())["description"]
        assert all(w in text for w in words[len(works)]), f"{package}: eser sayısı değişti, tanıtımı güncelleyin"
