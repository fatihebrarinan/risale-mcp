/** `/api/v1` istemcisi. Sözleşme `../api-v1.schema.json`, tipleri ondan üretilir (`scripts/uygulama-tipleri.py`). */
import Constants from 'expo-constants';
import { fetch } from 'expo/fetch';
import * as SecureStore from 'expo-secure-store';
import { AppState, Platform } from 'react-native';
import type { Answer, Block, Passage, Turn } from './api-v1';
import { M } from './metin';
import { CONSENT, LOOK, markInstalled, NEW_ON_IPHONE } from './yerel';

// öbür adres yalnız öykünücüde, yereldeki servisle deneme için (`scripts/uygulama-derle.sh emulator`)
const BASE = process.env.EXPO_PUBLIC_SUNUCU || 'https://chat.ayinedar.org/api/v1/';
const APP = `${Platform.OS}/${Constants.expoConfig?.version ?? '0'}`;

export class ApiError extends Error {
  constructor(public code: string, message: string) { super(message); }
}

// Anahtarlar şifreli depoda: hesabınki ve cihazın hesapsız anahtarı ayrı (çıkınca hesapsız sürer).
const ACCOUNT = 'hesap', EMAIL = 'eposta', GUEST = 'misafir';
let account: string | null = null, guest: string | null = null, loaded: Promise<string | null> | null = null;
let signedOut = () => {};
export const onSignedOut = (f: () => void) => { signedOut = f; };

/** Kayıtlı oturum: hesabın e-postası ya da null. */
export function session(): Promise<string | null> {
  return loaded ??= (async () => {
    if (NEW_ON_IPHONE) {                                // Anahtar Zinciri uygulama kaldırılınca silinmez
      for (const key of [ACCOUNT, EMAIL, GUEST, LOOK, CONSENT]) await SecureStore.deleteItemAsync(key);
      markInstalled();
    }
    account = await SecureStore.getItemAsync(ACCOUNT);
    guest = await SecureStore.getItemAsync(GUEST);
    return account ? SecureStore.getItemAsync(EMAIL) : null;
  })();
}
export const hasKey = async () => { await session(); return !!(account ?? guest); };

async function enter(d: { token: string; email: string }): Promise<string> {
  await session();
  account = d.token;
  await SecureStore.setItemAsync(ACCOUNT, d.token);
  await SecureStore.setItemAsync(EMAIL, d.email);
  return d.email;
}
async function leave(): Promise<void> {
  account = null;
  await SecureStore.deleteItemAsync(ACCOUNT);
  await SecureStore.deleteItemAsync(EMAIL);
}

async function bearer(): Promise<string> {
  await session();
  if (account) return account;
  if (!guest) {
    guest = (await call<{ token: string }>('guest', {}, false)).token;
    await SecureStore.setItemAsync(GUEST, guest);
  }
  return guest;
}

async function send(path: string, body?: object, auth = true, signal?: AbortSignal, again = false): ReturnType<typeof fetch> {
  const headers: Record<string, string> = { 'X-Ayinedar-App': APP, 'X-Dil': M.dil };
  if (auth) headers.Authorization = `Bearer ${await bearer()}`;
  if (body) headers['Content-Type'] = 'application/json';
  let r;
  try {
    r = await fetch(BASE + path, { method: body ? 'POST' : 'GET', headers, body: body && JSON.stringify(body), signal, credentials: 'omit' });
  } catch (e) {
    if (signal?.aborted) throw e;
    throw new ApiError('offline', M.baglanti);
  }
  if (!r.ok) {
    const error = await r.json().then((d) => d?.error, () => null);
    if (error?.code === 'signed_out' && auth) {
      if (account) { await leave(); signedOut(); }
      else {                                            // hesapsızın anahtarı eskimiş: yenisi alınır
        guest = null;
        await SecureStore.deleteItemAsync(GUEST);
        if (!again) return send(path, body, auth, signal, true);
      }
    }
    throw new ApiError(error?.code ?? 'server', error?.message ?? M.kayip);
  }
  return r;
}

async function call<T>(path: string, body?: object, auth = true): Promise<T> {
  return (await send(path, body, auth)).json();
}

export type Config = {
  examples: { title: string; questions: string[] }[]; max_question: number; max_turns: number; min_password: number; notice: string | null;
  min_version: string; google_client_id: string | null; google_client_id_ios?: string | null; apple_sign_in?: boolean; ai_notice?: { v: number; text: string }; support: string; links: { privacy: string; terms: string; about: string };
};
export const getConfig = () => call<Config>('config', undefined, false);
export const getText = (id: string, dir?: 'before' | 'after') =>
  call<Passage>(`text?id=${encodeURIComponent(id)}${dir ? `&dir=${dir}` : ''}`);
export const translate = (ids: string[]) =>
  call<{ translations: { id: string; label: string; text: string }[]; partial: boolean }>('translate', { ids });

// ------------------------------------------------------------ hesap

export type Me = { guest: true; keep: false } | { guest: false; email: string; keep: boolean; remaining: number | null; questions: number | null; has_password: boolean };
type Entered = { token: string; email: string };
export const getMe = () => call<Me>('me');
export const setKeep = (keep: boolean) => call<{ keep: boolean }>('me/settings', { keep });
export const login = async (email: string, password: string) => enter(await call<Entered>('auth/login', { email, password }, false));
export const sendCode = (email: string, purpose: 'register' | 'reset') =>
  call<{ delivery: string | null; minutes: number }>('auth/code', { email, purpose }, false);
export const codeStatus = (delivery: string) => call<{ state: string; reason?: string; help?: string }>(`auth/code/status?delivery=${encodeURIComponent(delivery)}`, undefined, false);
export const redeem = async (email: string, code: string, password: string) => enter(await call<Entered>('auth/redeem', { email, code, password }, false));
export const googleNonce = async () => (await call<{ nonce: string }>('auth/google/nonce', {}, false)).nonce;
export const googleEnter = async (id_token: string, nonce: string) => enter(await call<Entered>('auth/google', { id_token, nonce }, false));
export const appleNonce = async () => (await call<{ nonce: string }>('auth/apple/nonce', {}, false)).nonce;
export const appleEnter = async (key: { identity_token: string; code: string }, nonce: string) => enter(await call<Entered>('auth/apple', { ...key, nonce }, false));
export const logout = async () => { await call('auth/logout', {}).catch(() => {}); await leave(); };
export const deleteAccount = async (proof: { password: string } | { email: string }) => { await call('me/delete', proof); await leave(); };

// ------------------------------------------------------------ konuşmalar

export type Vote = 1 | 0 | -1;
export type Listed = { id: string; title: string; updated: number };
export type StoredTurn = { n: number; ts: number; question: string; feedback: Vote | null; feedback_id?: number; note?: string; shared?: boolean; answer: Answer };
/** Okuyucunun bu cevaba verdiği geri bildirim: sonradan değiştirilebilir (S32). */
export type Given = { vote: Vote; id?: number; note: string; shared: boolean };
export const getConversations = async () => (await call<{ conversations: Listed[] }>('conversations')).conversations;
export const getConversation = (id: string) => call<{ id: string; title: string; turns: StoredTurn[] }>(`conversation?id=${encodeURIComponent(id)}`);
export const renameConversation = (id: string, title: string) => call('conversation/rename', { id, title });
export const deleteConversation = (which: { id: string } | { all: true }) => call('conversation/delete', which);

// ------------------------------------------------------------ paylaşım, geri bildirim, bildirme

/** Cevabın yeri: saklanan konuşmada numarası, saklanmayanda sunucunun imzaladığı turu. */
export type Where = { conversation: string; n: number } | { turn: Turn };
export type Shared = { id: string; url: string; created: number; key?: string };
export const share = (body: { scope: 'answer' | 'conversation' } & ({ conversation: string; n: number } | { turns: Turn[] })) => call<Shared>('share', body);
export const getShares = async () => (await call<{ shares: { id: string; url: string; title: string; created: number }[] }>('shares')).shares;
export const unshare = (id: string, key?: string) => call('share/delete', { id, key });
export const sendFeedback = async (where: Where, vote: Vote, id?: number, note?: string, withText?: boolean) =>
  (await call<{ id: number }>('feedback', { ...where, vote, id, note, share: withText || undefined })).id;
export const sendReport = (where: Where, reason: string, note: string) => call('report', { ...where, reason, note });

// ------------------------------------------------------------ soru

export type Question = { question: string; detailed: boolean; turns: Turn[]; conversation?: string };
export type AskEvents = {
  job: (question: string, conversation: string | null) => void;
  status: (text: string, step: boolean) => void;
  block: (i: number, count: number, block: Block) => void;
  reset: () => void;
  offline: () => void;
};

const SILENT = 40_000;       // sunucu 15 saniyede bir yoklar: bu kadar sessiz bağlantı ölüdür
const SILENT_BACK = 17_000;  // arkadan dönünce aynı ölçü, beklemeden

/** Uygulama öndeyse `ms` bekler, arkadaysa öne gelmesini; öne gelince hemen döner. */
function pause(ms: number): Promise<void> {
  return new Promise((ok) => {
    const end = () => { clearTimeout(timer); sub.remove(); ok(); };
    const sub = AppState.addEventListener('change', (s) => { if (s === 'active') end(); });
    const timer = setTimeout(() => { if (AppState.currentState === 'active') end(); }, ms);
  });
}

/** Soruyu sorar ve cevabı akıtır; soru verilmezse süren ya da alınmamış cevabı alır (uygulama kapanmıştı), yoksa null. Cevap sunucuda bağlantıdan bağımsız sürer: bağlantı koparsa ya da uygulama arkaya
 *  geçerse son olaydan yeniden bağlanılır. Arkada geçen süre deneme sayılmaz, ilk deneme okuyucuya söylenmez. Cevabın
 *  tamamı alınınca sunucuya bildirilir (`ask/received`), o zamana kadar bellekte bekler. */
export async function ask(q: Question | null, on: AskEvents, signal: AbortSignal): Promise<Answer | null> {
  let last = 0, job: string | null = null, failures = 0, seen = Date.now();
  let link = new AbortController();
  const cut = () => link.abort();
  const connect = (path: string, body?: object) => { link = new AbortController(); seen = Date.now(); return send(path, body, true, link.signal); };
  const watch = setInterval(() => { if (AppState.currentState === 'active' && Date.now() - seen > SILENT) cut(); }, 5000);
  const back = AppState.addEventListener('change', (s) => { if (s === 'active' && Date.now() - seen > SILENT_BACK) cut(); });
  const received = () => { if (job) call('ask/received', { job }).catch(() => {}); };
  signal.addEventListener('abort', cut);
  try {
    for (let first = !!q; ; first = false) {
      try {
        const response = first && q
          ? await connect('ask', { question: q.question, length: q.detailed ? 'detailed' : 'short', ...(q.conversation ? { conversation: q.conversation } : { turns: q.turns }) })
          : await connect(`ask/stream?from=${Math.max(last, 1)}`);
        // soru sunucuya hiç varmamış ya da cevap artık bellekte değil (servis yeniden başlamış, bir saat geçmiş)
        if (response.status === 204 && !q && job === null) return null;
        if (response.status === 204) throw new ApiError('lost', job === null ? M.baglanti : M.kayip);
        for await (const { id, event, data } of events(response, () => { seen = Date.now(); })) {
          if (id) { last = id; failures = 0; }
          if (event === 'job') {
            if (q && job === null && data.question !== q.question) throw new ApiError('lost', M.baglanti);   // eski bir sorunun cevabı
            job = data.id ?? '';
            on.job(data.question, data.conversation);
          } else if (event === 'status') on.status(data.text, data.step);
          else if (event === 'block') on.block(data.i, data.count, data.block);
          else if (event === 'reset') on.reset();
          else if (event === 'done') { received(); return data as Answer; }
          else if (event === 'error') { received(); throw new ApiError(data.code, data.message); }
        }
      } catch (e) {
        if (signal.aborted) throw e;
        if (e instanceof ApiError && e.code !== 'offline' && !(e.code === 'server' && !first)) throw e;
      }
      if (AppState.currentState === 'active' && ++failures > (job === null ? 5 : 15)) throw new ApiError('offline', M.baglanti);
      if (failures > 1) on.offline();
      await pause(failures < 2 ? 300 : Math.min(1000 * failures, 8000));
      if (signal.aborted) throw new ApiError('lost', M.kayip);
    }
  } finally {
    clearInterval(watch); back.remove(); signal.removeEventListener('abort', cut);
  }
}

async function* events(r: Awaited<ReturnType<typeof send>>, alive: () => void): AsyncGenerator<{ id: number; event: string; data: any }> {
  const reader = r.body!.getReader();
  const decoder = new TextDecoder();
  let buffer = '';
  for (; ;) {
    const { value, done } = await reader.read();
    alive();
    if (done) return;
    buffer += decoder.decode(value, { stream: true });
    for (let end; (end = buffer.indexOf('\n\n')) >= 0; buffer = buffer.slice(end + 2)) {
      const fields: Record<string, string> = {};
      for (const line of buffer.slice(0, end).split('\n')) {
        const at = line.indexOf(': ');
        if (at > 0) fields[line.slice(0, at)] = line.slice(at + 2);
      }
      if (fields.event) yield { id: Number(fields.id ?? 0), event: fields.event, data: JSON.parse(fields.data) };
    }
  }
}
