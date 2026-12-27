import * as SecureStore from 'expo-secure-store';
import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from 'react';
import { AppState, useColorScheme } from 'react-native';
import { phoneLang, setLang, type Lang, type LangChoice } from './metin';
import { acik, koyu } from './tema.uretilen';
import { LOOK, NEW_ON_IPHONE } from './yerel';

export const FONT = { metin: 'AyinedarMetin', arayuz: 'AyinedarArayuz', ad: 'AyinedarAd', arapca: 'AyinedarArapca', kuran: 'AyinedarKuran' };
/** Uygulamanın kendi yazı ayarı, telefonun yazı büyütmesiyle çarpılır. Arapçanınki ayrıdır. */
export const SCALES = [0.8, 0.9, 1, 1.15, 1.35, 1.6];
const NORMAL = 2;

export type Mode = 'sistem' | 'acik' | 'koyu';
type Look = { mode: Mode; text: number; arabic: number; choice: LangChoice };
type Theme = Look & { c: typeof acik; dark: boolean; lang: Lang; scale: number; arScale: number; change: (part: Partial<Look>) => void };
/** İki rengin karışımı (sitedeki `color-mix`): `part` ilkinin payı. */
export const mix = (a: string, b: string, part: number) =>
  '#' + [1, 3, 5].map((i) => Math.round(parseInt(a.slice(i, i + 2), 16) * part + parseInt(b.slice(i, i + 2), 16) * (1 - part)).toString(16).padStart(2, '0')).join('');
const START: Look = { mode: 'sistem', text: NORMAL, arabic: NORMAL, choice: 'sistem' };
const Ctx = createContext<Theme>({ ...START, c: acik, dark: false, lang: 'tr', scale: 1, arScale: 1, change: () => {} });
export const useTheme = () => useContext(Ctx);

const step = (n: unknown) => (typeof n === 'number' && SCALES[n] ? n : NORMAL);

/** Kayıtlı seçim ilk çizimden önce okunur: ekran yanlış dilde ya da temada açılıp değişmesin, ilk istek doğru dille gitsin. */
function stored(): Look {
  if (NEW_ON_IPHONE) return START;
  try {
    const saved = JSON.parse(SecureStore.getItem(LOOK) ?? 'null');
    if (!saved) return START;
    return {
      mode: ['acik', 'koyu'].includes(saved.mode) ? saved.mode : 'sistem', text: step(saved.text), arabic: step(saved.arabic),
      choice: ['tr', 'en'].includes(saved.choice) ? saved.choice : 'sistem',
    };
  } catch { return START; }
}

export function ThemeProvider({ children }: { children: ReactNode }) {
  const system = useColorScheme() === 'dark';
  const [look, setLook] = useState<Look>(stored);
  const [phone, setPhone] = useState<Lang>(phoneLang);
  useEffect(() => {                                            // telefonun dili uygulama arkadayken değişmiş olabilir
    const sub = AppState.addEventListener('change', (s) => { if (s === 'active') setPhone(phoneLang()); });
    return () => sub.remove();
  }, []);
  const value = useMemo(() => {
    const dark = look.mode === 'sistem' ? system : look.mode === 'koyu';
    const lang = look.choice === 'sistem' ? phone : look.choice;
    setLang(lang);
    return {
      ...look, dark, lang, c: dark ? koyu : acik, scale: SCALES[look.text], arScale: SCALES[look.arabic],
      change: (part: Partial<Look>) => {
        const next = { ...look, ...part };
        setLook(next);
        SecureStore.setItemAsync(LOOK, JSON.stringify(next)).catch(() => {});
      },
    };
  }, [look, system, phone]);
  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}
