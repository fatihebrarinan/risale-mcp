"""E7.1 ön ölçüm: senedi metinden kuralla ayırmak (2026-12-02; deneme, veri yazılmaz).

Kural, senedi baskıda ayrı duran yedi kitapta (Kütüb-i Sitte, Muvatta) altın ayrımla ölçülür: ayrılmamış metne
uygulanır, bulduğu sınır baskınınkiyle karşılaştırılır. Sızıntı: senetten 4+ kelimenin metne geçmesi. Sonuç
kuralın durduğu yere göre verilir; yalnız "Peygambere geçiş" güvenilir çıktı (sızıntı %2,4). Sonda öbür kitaplarda
baskının «…» işaretinin payı.

    python3 scripts/e7/senet_deneme.py [data/library/hadis/kutub]
"""
import collections
import json
import re
import sys
from pathlib import Path

K = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / 'data/library/hadis/kutub'
GOLD = ['bukhari', 'muslim', 'abudawud', 'tirmidhi', 'nasai', 'ibnmajah', 'malik']
OTHER = ['musned', 'darimi', 'ihsan', 'mucem-sagir', 'mustedrek', 'semail', 'mecma', 'kenz', 'delail', 'sifa',
         'feyz', 'kesfulhafa']
CHAIN = {'حدثنا', 'أخبرنا', 'ثنا', 'نا', 'أنا', 'أنبأنا', 'أنبأ', 'حدثني', 'أخبرني', 'سمعت', 'عن', 'وحدثنا', 'وأخبرنا',
         'وحدثني', 'حدثه', 'أخبره', 'سمع', 'حدثناه', 'أخبرناه', 'وثنا', 'ح', 'عنه', 'عنها', 'عنهما'}
SAY = {'قال', 'قالت', 'يقول', 'تقول', 'قالا', 'أنه', 'أنها', 'يحدث', 'يخبر'}
SALLA = ['صلى', 'الله', 'عليه', 'وسلم']


def words(t):
    return re.findall(r'[؀-ۿ]+', re.sub(r'[ً-ْٰ]', '', t))


def split(ws):
    """(metnin başladığı kelime sırası, kuralın durduğu yer)."""
    last = None
    for i, w in enumerate(ws):
        if w in CHAIN:
            if last is not None and i - last > 9:      # zincir koptu
                break
            last = i
    if last is None:
        return 0, 'zincir yok'
    j = k = last + 1
    while k < min(len(ws), j + 9) and ws[k] not in SAY and ws[k] not in ('أن', 'رسول', 'النبي'):
        k += 1                                       # son râvinin adı
    seg = ws[k:k + 12]
    for n in range(len(seg) - 3):
        if seg[n:n + 4] == SALLA:
            m = k + n + 4
            while m < len(ws) and ws[m] in SAY | {'وهو'}:
                m += 1
            return m, 'Peygambere geçiş'
    if k < len(ws) and ws[k] in SAY:
        return k + 1, 'son râviden sonra قال'
    if k < len(ws) and ws[k] == 'أن':
        return k, 'son râviden sonra أن'
    return k, 'işaretsiz'


def main():
    st = collections.defaultdict(collections.Counter)
    for b in GOLD:
        for h in json.loads((K / f'{b}.json').read_text())['hadiths']:
            if not h.get('isnad') or not h.get('matn'):
                continue
            iw, mw = words(h['isnad']), words(h['matn'])
            p, why = split(iw + mw)
            d = p - len(iw)
            s = st[why]
            s['n'] += 1
            s['leak'] += d <= -4
            s['near'] += abs(d) <= 3
    total = sum(s['n'] for s in st.values())
    print(f'Altın ayrımlı yedi kitap: {total} rivayet')
    for why, s in sorted(st.items(), key=lambda x: -x[1]['n']):
        n = s['n']
        print(f"  {why:24} {n:6} (%{100 * n / total:4.1f})  sızıntı≥4 %{100 * s['leak'] / n:4.1f}"
              f"  ±3 kelime %{100 * s['near'] / n:4.1f}")
    print('\nÖbür kitaplarda baskının «…» işareti:')
    for b in OTHER:
        d = json.loads((K / f'{b}.json').read_text())['hadiths']
        g = sum('«' in h['text'][:1500] for h in d)
        print(f'  {b:12} {len(d):6} rivayet, «…» %{100 * g / len(d):.0f}')


if __name__ == '__main__':
    main()
