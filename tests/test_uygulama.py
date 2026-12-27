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
    """Metinler `metin.ts`'te, iki dilde: kullanılmayan ya da orada olmayan anahtar yok, noktalı virgül yok (kullanıcının
    kararı), İngilizcede çevrilmemiş Türkçe yok."""
    import re
    text = (APP / "src" / "metin.ts").read_text(encoding="utf-8")
    keys, english = (set(re.findall(r"^  (\w+):", part, re.M)) for part in text.split("\nconst en: typeof tr = {"))
    assert keys == english
    names = ("ad:", "diller:", "surum:")                        # özel adlar ve dillerin kendi adı
    lines = [x for x in text.split("\nconst en: typeof tr = {")[1].split("\n};")[0].split("\n") if not x.strip().startswith(names)]
    assert not [x for x in lines if re.search("[çğıöşüâîûÇĞİÖŞÜ]", x)]
    used = set()
    for path in [APP / "App.tsx", *(APP / "src").glob("*.ts*")]:
        used |= set(re.findall(r"\bM\.(\w+)", path.read_text(encoding="utf-8")))
    assert used == keys
    assert not [s for s in re.findall(r"'[^'\n]*'|`[^`]*`", text) if ";" in s]


def test_iphone_parts_stay_out_of_android():
    """S31: iPhone'un modülleri Android paketine girmez, ikisi aynı yazı tiplerini taşır."""
    import json
    import re
    package = json.loads((APP / "package.json").read_text(encoding="utf-8"))
    source = {p.name: p.read_text(encoding="utf-8") for p in [APP / "App.tsx", *(APP / "src").glob("*.ts*")]}
    iphone = {"expo-apple-authentication", "expo-crypto", "expo-web-browser"}
    assert set(package["expo"]["autolinking"]["android"]["exclude"]) == iphone
    assert iphone <= set(re.findall(r"from '([^']+)'", source.pop("GirisYollari.ios.ts")))
    assert not [name for name, text in source.items() if iphone & set(re.findall(r"from '([^']+)'", text))]
    fonts = next(p[1] for p in json.loads((APP / "app.json").read_text(encoding="utf-8"))["expo"]["plugins"] if p[0] == "expo-font")
    android = {d["path"] for f in fonts["android"]["fonts"] for d in f["fontDefinitions"]}
    assert set(fonts["ios"]["fonts"]) == android == {f"./assets/fonts/{name}" for name in tasarim.APP_FONTS}
