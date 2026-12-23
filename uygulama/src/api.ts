/** `/api/v1` istemcisi. Sözleşme `../api-v1.schema.json`, tipleri ondan üretilir (`scripts/uygulama-tipleri.py`). */
import Constants from 'expo-constants';
import { fetch } from 'expo/fetch';
import * as SecureStore from 'expo-secure-store';
import { Platform } from 'react-native';
import type { Answer, Block, Passage, Turn } from './api-v1';
import { M } from './metin';

const BASE = 'https://chat.ayinedar.org/api/v1/';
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

async function send(path: string, body?: object, auth = true, signal?: AbortSignal) {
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
    if (error?.code === 'signed_out') { token = null; await SecureStore.deleteItemAsync('anahtar'); }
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

/** Soruyu sorar ve cevabı akıtır. Bağlantı koparsa cevap sunucuda sürer: son olaydan yeniden bağlanır. */
export async function ask(question: string, detailed: boolean, turns: Turn[], on: AskEvents, signal: AbortSignal): Promise<Answer> {
  let last = 0;
  let response = await send('ask', { question, length: detailed ? 'detailed' : 'short', turns }, true, signal);
  for (let failures = 0; ;) {
    try {
      for await (const { id, event, data } of events(response)) {
        if (id) { last = id; failures = 0; }
        if (event === 'status') on.status(data.text, data.step);
        else if (event === 'block') on.block(data.i, data.count, data.block);
        else if (event === 'reset') on.reset();
        else if (event === 'done') return data as Answer;
        else if (event === 'error') throw new ApiError(data.code, data.message);
      }
    } catch (e) {
      if (signal.aborted || e instanceof ApiError) throw e;
    }
    for (; ;) {
      if (++failures > 12) throw new ApiError('offline', M.baglanti);
      on.offline();
      await new Promise((ok) => setTimeout(ok, Math.min(1000 * failures, 8000)));
      try {
        response = await send(`ask/stream?from=${Math.max(last, 1)}`, undefined, true, signal);
        break;
      } catch (e) {
        if (!(e instanceof ApiError) || e.code !== 'offline') throw e;
      }
    }
    if (response.status === 204) throw new ApiError('lost', M.kayip);
  }
}

async function* events(r: Awaited<ReturnType<typeof send>>): AsyncGenerator<{ id: number; event: string; data: any }> {
  const reader = r.body!.getReader();
  const decoder = new TextDecoder();
  let buffer = '';
  for (; ;) {
    const { value, done } = await reader.read();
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
