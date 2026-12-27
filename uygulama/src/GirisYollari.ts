/** Telefonun kendi giriş yolları, Android'de: Google, telefonun hesap seçicisiyle. iPhone'unkiler `GirisYollari.ios.ts`'tedir,
 *  Metro dosyayı platforma göre seçer: iPhone'un modülleri Android paketine girmez (`package.json` `autolinking`). */
import type { ReactNode } from 'react';
import GoogleGiris from '../modules/google-giris';
import type { Config } from './api';

export type Google = { client: (c: Config) => string | null; signIn: (client: string, nonce: string) => Promise<string | null>; detail: () => string };
export type AppleKey = { identity_token: string; code: string };
export type Apple = {
  ready: (c: Config) => boolean;
  signIn: (nonce: string) => Promise<AppleKey | null>;                // null: vazgeçti
  Button: (p: { press: () => void; dark: boolean; off: boolean }) => ReactNode;
};

export const google: Google | null = GoogleGiris && {
  client: (c) => c.google_client_id,
  signIn: (client, nonce) => GoogleGiris!.signIn(client, nonce),
  detail: () => GoogleGiris!.identity(),
};
export const apple: Apple | null = null;
