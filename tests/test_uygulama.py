"""S30.5: telefon uygulamasının üretilen dosyaları kaynaklarıyla aynı mı (tipler, renkler)."""
import importlib.util

from risale_mcp import tasarim
from risale_mcp.paths import ROOT

APP = ROOT / "uygulama"


def test_types_come_from_the_contract():
    spec = importlib.util.spec_from_file_location("tipler", ROOT / "scripts" / "uygulama-tipleri.py")
    tipler = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tipler)
    assert (APP / "src" / "api-v1.d.ts").read_text(encoding="utf-8") == tipler.render()


def test_theme_comes_from_the_palette():
    assert (APP / "src" / "tema.uretilen.ts").read_text(encoding="utf-8") == tasarim.app_theme()
    assert all((APP / "assets" / "fonts" / name).exists() for name in tasarim.APP_FONTS)


def test_interface_text_lives_in_one_file():
    """Metinler `metin.ts`'te: kullanılmayan ya da orada olmayan anahtar yok, noktalı virgül yok (kullanıcının kararı)."""
    import re
    text = (APP / "src" / "metin.ts").read_text(encoding="utf-8")
    keys = set(re.findall(r"^  (\w+):", text, re.M))
    used = set()
    for path in [APP / "App.tsx", *(APP / "src").glob("*.ts*")]:
        used |= set(re.findall(r"\bM\.(\w+)", path.read_text(encoding="utf-8")))
    assert used == keys
    assert not [s for s in re.findall(r"'[^'\n]*'|`[^`]*`", text) if ";" in s]
