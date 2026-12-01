"""Metin kullanım izinleri: `docs/izinler.md`'nin koddaki karşılığı (H3, `docs/tefsir-altyapi-plani.md`).

Her eser bir izin kaydına bağlıdır (`Work.permission`; verilmezse kaynağın sitesinden). Genel profil (sunucuya giden
veritabanı) yalnız `public` izinli eserleri kurar; izin kaydı olmayan ya da reddedilen kaynaktan gelen bir eser
genel profile girmeye kalkarsa kurulum durur (`build_db`). Eser sessizce düşmez: kullanıcı ya izni yazar ya eseri
`private` yapar. İstisna `Work.public_without_record`: kullanıcının kararını bekleyen açık mesele; kurulum raporu
her seferinde uyarır.

Yeni izin önce `docs/izinler.md`'ye, sonra buraya yazılır; ikisi aynı şeyi söylemelidir.
"""

from dataclasses import dataclass
from enum import StrEnum

from risale_mcp.catalog.model import Site


class Kind(StrEnum):
    GRANTED = "izin"           # kaynak açıkça izin verdi
    LICENCE = "lisans"         # genel lisans ya da telif bildirimiyle serbest
    UNRECORDED = "kayit-yok"   # izin kaydı yok
    REFUSED = "reddetti"       # kaynak izin vermedi
    PUBLIC_DOMAIN = "kamu"     # telifi düşmüş eser; yayımlandığı yer yazım ve imlânın hakkını saklamıyor


@dataclass(frozen=True)
class Permission:
    key: str
    source: str                # kim
    kind: Kind
    conditions: str            # şart
    record: str                # nasıl, ne zaman (izinler.md'deki "Kayıt")

    @property
    def public(self) -> bool:
        return self.kind in (Kind.GRANTED, Kind.LICENCE, Kind.PUBLIC_DOMAIN)


PERMISSIONS: dict[str, Permission] = {p.key: p for p in (
    Permission("erisale", "erisale.com (e-Risale)", Kind.GRANTED, "Kaynak gösterilecek",
               "Sözlü izin, görüşme 2026-10-30; her kullanım, kullanıcının bildirimi 2026-11-05"),
    Permission("risaleoku", "risaleoku.com", Kind.GRANTED, "Kazanç olmayacak, kaynak gösterilecek",
               "Site sahibinin yazılı cevabı (data/raw/kullanici/izinler/); her kullanım, 2026-11-05"),
    Permission("kesif", "Keşif Yolculukları Risale-i Nur Eğitim Programı (Ediz Sözüer)", Kind.LICENCE,
               "Asliyetini korumak ve kaynak belirtmek", "Telif bildirimi"),
    Permission("kastamonur", "kastamonur.com", Kind.GRANTED, "Kayıtlı değil", "Kullanıcının bildirimi, 2026-11-02"),
    Permission("nurpedia", "nurpedia.org", Kind.GRANTED, "Şart yok (\"uygun bulduğunuz şekilde\"); kaynak gösterme ricası",
               "Yazılı cevap, 2026-11-05 (data/raw/kullanici/izinler/)"),
    Permission("kullanici", "Kullanıcının dosyası", Kind.UNRECORDED, "Hak sahibi kayıtlı değil", "Kayıt yok"),
    Permission("risale-online", "risale.online (Hayrat)", Kind.UNRECORDED, "Kayıtlı değil", "Kayıt yok"),
    Permission("rasaelalnour", "Hizmet Vakfı (rasaelalnour.com)", Kind.REFUSED, "İzin verilmedi", "2026-10-30"),
    Permission("openiti", "OpenITI (KITAB projesi, Aga Khan University)", Kind.LICENCE,
               "CC BY-NC-SA 4.0: kaynak gösterilir (dosya ve sürüm), ticari kullanılmaz, aynı lisansla paylaşılır",
               "Lisans (Zenodo sürüm kaydı)"),
    Permission("archive-org-elmalili", "archive.org (ElmaliliKuranTefsiri; Mürşit 3.2 metni)", Kind.PUBLIC_DOMAIN,
               "Müellif 1942'de vefat etti, telif 2013'te düştü; sayfada telif ya da hak saklı notu yok; kaynak "
               "gösterilir", "Kullanıcının kararı 2026-11-22 (avukat görüşü) ve 2026-12-01 (A yolu)"),
    Permission("yeniasya", "Yeni Asya", Kind.UNRECORDED, "Ortak proje planda; mevcut veri kullanılmıyor", "Kayıt yok"),
)}

# Okuyucuya gösterilen kısa kaynak adı (izinlerin "kaynak gösterilecek" şartı; S12.11, B11). Anahtar izin kaydıdır
# (`works.permission`).
SOURCE_LABELS = {
    "erisale": "e-Risale", "risaleoku": "risaleoku.com", "kesif": "Keşif Yolculukları Risale-i Nur Eğitim Programı",
    "nurpedia": "nurpedia.org", "openiti": "OpenITI", "kastamonur": "kastamonur.com",
    "risale-online": "risale.online", "rasaelalnour": "rasaelalnour.com", "archive-org-elmalili": "archive.org",     # yalnız yerel (`private`) eserler
}

SITE_PERMISSION = {
    Site.ERISALE: "erisale", Site.RISALEOKU_APP: "risaleoku", Site.RISALEOKU: "risaleoku", Site.KESIF: "kesif",
    Site.KASTAMONUR: "kastamonur", Site.KULLANICI: "kullanici", Site.RISALE_ONLINE: "risale-online",
    Site.RASAELALNOUR: "rasaelalnour", Site.YENIASYA: "yeniasya", Site.NURPEDIA: "nurpedia",
    Site.OPENITI: "openiti", Site.ARCHIVE_ORG: "archive-org-elmalili",
}


def source_label(permission: str | None) -> str | None:
    """Kaynakça satırının sonundaki kaynak adı (B11): "e-Risale", "risaleoku.com", "OpenITI"."""
    return SOURCE_LABELS.get(permission) if permission else None


def book_source_label(source: dict) -> str | None:
    """Hadis kitabının kaynak kaydından (`lib_books.source`) kaynak adı: "site" ya da adı OpenITI olan kayıt."""
    if site := source.get("site"):
        return source_label(SITE_PERMISSION.get(Site(site)) if site in set(Site) else site)
    return "OpenITI" if str(source.get("name", "")).startswith("OpenITI") else None

