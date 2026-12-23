import * as SecureStore from 'expo-secure-store';
import { createContext, useContext, useEffect, useMemo, useState, type ReactNode } from 'react';
import { useColorScheme } from 'react-native';
import { acik, koyu } from './tema.uretilen';

export const FONT = { metin: 'AyinedarMetin', arayuz: 'AyinedarArayuz', ad: 'AyinedarAd', arapca: 'AyinedarArapca', kuran: 'AyinedarKuran' };
/** Uygulamanın kendi yazı ayarı, telefonun yazı büyütmesiyle çarpılır. */
export const SCALES = [0.9, 1, 1.15, 1.35, 1.6];

type Theme = { c: typeof acik; dark: boolean; scale: number; nextScale: () => void };
const Ctx = createContext<Theme>({ c: acik, dark: false, scale: 1, nextScale: () => {} });
export const useTheme = () => useContext(Ctx);

export function ThemeProvider({ children }: { children: ReactNode }) {
  const dark = useColorScheme() === 'dark';
  const [step, setStep] = useState(1);
  useEffect(() => { SecureStore.getItemAsync('yazi').then((v) => { if (v && SCALES[+v]) setStep(+v); }).catch(() => {}); }, []);
  const value = useMemo(() => ({
    c: dark ? koyu : acik, dark, scale: SCALES[step],
    nextScale: () => { const n = (step + 1) % SCALES.length; setStep(n); SecureStore.setItemAsync('yazi', String(n)).catch(() => {}); },
  }), [dark, step]);
  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}
