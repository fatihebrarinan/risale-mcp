/** `/api/v1` istemcisi. Sözleşme `../api-v1.schema.json`, tipleri ondan üretilir (`scripts/uygulama-tipleri.py`). */
import Constants from 'expo-constants';
import { fetch } from 'expo/fetch';
import * as SecureStore from 'expo-secure-store';
import { AppState, Platform } from 'react-native';
import type { Answer, Block, Passage, Turn } from './api-v1';
import { M } from './metin';

// öbür adres yalnız öykünücüde, yereldeki servisle deneme için (`scripts/uygulama-derle.sh emulator`)
const BASE = process.env.EXPO_PUBLIC_SUNUCU || 'https://chat.ayinedar.org/api/v1/';
const APP = `${Platform.OS}/${Constants.expoConfig?.version ?? '0'}`;

export class ApiError extends Error {
  constructor(public code: string, message: string) { super(message); }
}

let token: string | null = null;

async function bearer(): Promise<string> {
  token ??= await SecureStore.getItemAsync('anahtar');
  if (!token) {
    token = (await call<{ token: string }>('guest', {}, false)).token;
    await SecureStore.setItemAsync('anahtar', token);
  }
  return token;
}

async function send(path: string, body?: object, auth = true, signal?: AbortSignal, again = false): ReturnType<typeof fetch> {
  const headers: Record<string, string> = { 'X-Ayinedar-App': APP, 'Accept-Language': 'tr' };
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
    if (error?.code === 'signed_out') {
      const guest = token?.startsWith('misafir.');
      token = null;
      await SecureStore.deleteItemAsync('anahtar');
      if (guest && auth && !again) return send(path, body, auth, signal, true);   // hesapsızın anahtarı eskimiş: yenisi alınır
    }
    throw new ApiError(error?.code ?? 'server', error?.message ?? M.kayip);
  }
  return r;
}

async function call<T>(path: string, body?: object, auth = true): Promise<T> {
  return (await send(path, body, auth)).json();
}

export type Config = { examples: { title: string; questions: string[] }[]; max_question: number };
export const getConfig = () => call<Config>('config', undefined, false);
export const getText = (id: string, dir?: 'before' | 'after') =>
  call<Passage>(`text?id=${encodeURIComponent(id)}${dir ? `&dir=${dir}` : ''}`);
export const translate = (ids: string[]) =>
  call<{ translations: { id: string; label: string; text: string }[]; partial: boolean }>('translate', { ids });

export type AskEvents = {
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

/** Soruyu sorar ve cevabı akıtır. Cevap sunucuda bağlantıdan bağımsız sürer: bağlantı koparsa ya da uygulama arkaya
 *  geçerse son olaydan yeniden bağlanılır. Arkada geçen süre deneme sayılmaz, ilk deneme okuyucuya söylenmez. Cevabın
 *  tamamı alınınca sunucuya bildirilir (`ask/received`), o zamana kadar bellekte bekler. */
export async function ask(question: string, detailed: boolean, turns: Turn[], on: AskEvents, signal: AbortSignal): Promise<Answer> {
  let last = 0, job: string | null = null, failures = 0, seen = Date.now();
  let link = new AbortController();
  const cut = () => link.abort();
  const connect = (path: string, body?: object) => { link = new AbortController(); seen = Date.now(); return send(path, body, true, link.signal); };
  const watch = setInterval(() => { if (AppState.currentState === 'active' && Date.now() - seen > SILENT) cut(); }, 5000);
  const back = AppState.addEventListener('change', (s) => { if (s === 'active' && Date.now() - seen > SILENT_BACK) cut(); });
  const received = () => { if (job) call('ask/received', { job }).catch(() => {}); };
  signal.addEventListener('abort', cut);
  try {
    for (let first = true; ; first = false) {
      try {
        const response = first
          ? await connect('ask', { question, length: detailed ? 'detailed' : 'short', turns })
          : await connect(`ask/stream?from=${Math.max(last, 1)}`);
        // soru sunucuya hiç varmamış ya da cevap artık bellekte değil (servis yeniden başlamış, bir saat geçmiş)
        if (response.status === 204) throw new ApiError('lost', job === null ? M.baglanti : M.kayip);
        for await (const { id, event, data } of events(response, () => { seen = Date.now(); })) {
          if (id) { last = id; failures = 0; }
          if (event === 'job') {
            if (job === null && data.question !== question) throw new ApiError('lost', M.baglanti);   // eski bir sorunun cevabı
            job = data.id ?? '';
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
