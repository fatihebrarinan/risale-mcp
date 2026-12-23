import * as SecureStore from 'expo-secure-store';
import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from 'react';
import { useColorScheme } from 'react-native';
import { acik, koyu } from './tema.uretilen';

export const FONT = { metin: 'AyinedarMetin', arayuz: 'AyinedarArayuz', ad: 'AyinedarAd', arapca: 'AyinedarArapca', kuran: 'AyinedarKuran' };
/** Uygulamanın kendi yazı ayarı, telefonun yazı büyütmesiyle çarpılır. Arapçanınki ayrıdır. */
export const SCALES = [0.8, 0.9, 1, 1.15, 1.35, 1.6];
const NORMAL = 2;

export type Mode = 'sistem' | 'acik' | 'koyu';
type Look = { mode: Mode; text: number; arabic: number };
type Theme = Look & { c: typeof acik; dark: boolean; scale: number; arScale: number; change: (part: Partial<Look>) => void };
/** İki rengin karışımı (sitedeki `color-mix`): `part` ilkinin payı. */
export const mix = (a: string, b: string, part: number) =>
  '#' + [1, 3, 5].map((i) => Math.round(parseInt(a.slice(i, i + 2), 16) * part + parseInt(b.slice(i, i + 2), 16) * (1 - part)).toString(16).padStart(2, '0')).join('');
const START: Look = { mode: 'sistem', text: NORMAL, arabic: NORMAL };
const Ctx = createContext<Theme>({ ...START, c: acik, dark: false, scale: 1, arScale: 1, change: () => {} });
export const useTheme = () => useContext(Ctx);

const step = (n: unknown) => (typeof n === 'number' && SCALES[n] ? n : NORMAL);

export function ThemeProvider({ children }: { children: ReactNode }) {
  const system = useColorScheme() === 'dark';
  const [look, setLook] = useState<Look>(START);
  useEffect(() => {
    SecureStore.getItemAsync('gorunum').then((v) => {
      const saved = v ? JSON.parse(v) : null;
      if (saved) setLook({ mode: ['acik', 'koyu'].includes(saved.mode) ? saved.mode : 'sistem', text: step(saved.text), arabic: step(saved.arabic) });
    }).catch(() => {});
  }, []);
  const value = useMemo(() => {
    const dark = look.mode === 'sistem' ? system : look.mode === 'koyu';
    return {
      ...look, dark, c: dark ? koyu : acik, scale: SCALES[look.text], arScale: SCALES[look.arabic],
      change: (part: Partial<Look>) => {
        const next = { ...look, ...part };
        setLook(next);
        SecureStore.setItemAsync('gorunum', JSON.stringify(next)).catch(() => {});
      },
    };
  }, [look, system]);
  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}
