/** iPhone'un giriş yolları (S31.3). Google sistemin güvenli giriş penceresinde açılır (PKCE, yönlendirme uygulamanın kendi
 *  şemasına), Apple telefonun kendi penceresinde. App Store kuralı 4.8: Google ancak Apple da hazırsa gösterilir. */
import * as AppleAuthentication from 'expo-apple-authentication';
import * as Crypto from 'expo-crypto';
import * as WebBrowser from 'expo-web-browser';
import { createElement } from 'react';
import { View } from 'react-native';
import type { Apple, Google } from './GirisYollari';

const hex = (n: number) => Array.from(Crypto.getRandomBytes(n), (b) => b.toString(16).padStart(2, '0')).join('');
const query = (fields: Record<string, string>) => Object.entries(fields).map(([k, v]) => `${k}=${encodeURIComponent(v)}`).join('&');
const field = (url: string, name: string) => { const m = url.match(new RegExp(`[?&]${name}=([^&#]*)`)); return m && decodeURIComponent(m[1]); };

export const google: Google | null = {
  client: (c) => (c.apple_sign_in ? c.google_client_id_ios ?? null : null),
  signIn: async (client, nonce) => {
    const back = `${client.split('.').reverse().join('.')}:/oauth2redirect`;
    const verifier = hex(32), state = hex(16);
    const digest = await Crypto.digestStringAsync(Crypto.CryptoDigestAlgorithm.SHA256, verifier, { encoding: Crypto.CryptoEncoding.BASE64 });
    const challenge = digest.replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
    const result = await WebBrowser.openAuthSessionAsync(`https://accounts.google.com/o/oauth2/v2/auth?${query({
      client_id: client, redirect_uri: back, response_type: 'code', scope: 'openid email', prompt: 'select_account',
      code_challenge: challenge, code_challenge_method: 'S256', nonce, state,
    })}`, back);
    if (result.type !== 'success') return null;
    const code = field(result.url, 'code');
    if (field(result.url, 'error') === 'access_denied') return null;
    if (!code || field(result.url, 'state') !== state) throw new Error(field(result.url, 'error') ?? 'state');
    const answer = await fetch('https://oauth2.googleapis.com/token', {
      method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: query({ client_id: client, code, code_verifier: verifier, grant_type: 'authorization_code', redirect_uri: back }),
    });
    const got = await answer.json().catch(() => ({}));
    if (!got.id_token) throw new Error(got.error ?? `${answer.status}`);
    return got.id_token;
  },
  detail: () => '',
};

export const apple: Apple | null = {
  ready: (c) => !!c.apple_sign_in,
  signIn: async (nonce) => {
    try {
      const got = await AppleAuthentication.signInAsync({ nonce, requestedScopes: [AppleAuthentication.AppleAuthenticationScope.EMAIL] });
      if (!got.identityToken || !got.authorizationCode) throw new Error('token');
      return { identity_token: got.identityToken, code: got.authorizationCode };
    } catch (e) {
      if ((e as { code?: string }).code === 'ERR_REQUEST_CANCELED') return null;
      throw e;
    }
  },
  // düğmenin görünüşünü ve yazısını Apple verir (kendi kuralı), dili uygulamanınki değil telefonunkidir
  Button: ({ press, dark, off }) => createElement(View, { style: { marginTop: 18, opacity: off ? 0.5 : 1 }, pointerEvents: off ? 'none' : 'auto' },
    createElement(AppleAuthentication.AppleAuthenticationButton, {
      buttonType: AppleAuthentication.AppleAuthenticationButtonType.CONTINUE,
      buttonStyle: dark ? AppleAuthentication.AppleAuthenticationButtonStyle.WHITE : AppleAuthentication.AppleAuthenticationButtonStyle.BLACK,
      cornerRadius: 12, style: { height: 48 }, onPress: press,
    })),
};
