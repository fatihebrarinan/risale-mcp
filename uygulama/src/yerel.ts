/** Telefonda duranlar: hesapsızın son konuşması ve açtığı paylaşımların kaldırma anahtarları. Uygulamanın kendi
 *  klasöründe, yedeğe girmez (`allowBackup: false`). Anahtarlar `api.ts`'te, şifreli depoda. */
import { File, Paths } from 'expo-file-system';
import type { Answer } from './api-v1';

export type LocalTurn = { question: string; answer: Answer };
export type LocalShare = { id: string; url: string; key: string; title: string };

function read<T>(name: string, empty: T): T {
  try {
    const file = new File(Paths.document, name);
    return file.exists ? JSON.parse(file.textSync()) : empty;
  } catch { return empty; }
}
function write(name: string, value: unknown[]): void {
  try {
    const file = new File(Paths.document, name);
    if (value.length) file.write(JSON.stringify(value));
    else if (file.exists) file.delete();
  } catch { /* yer yoksa konuşma ekranda sürer, saklanmaz */ }
}

export const localTurns = () => read<LocalTurn[]>('konusma.json', []);
export const saveLocalTurns = (turns: LocalTurn[]) => write('konusma.json', turns);
export const localShares = () => read<LocalShare[]>('paylasimlar.json', []);
export const saveLocalShares = (shares: LocalShare[]) => write('paylasimlar.json', shares);
