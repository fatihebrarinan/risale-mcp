/** Telefonda duranlar: hesapsızın son konuşması ve açtığı paylaşımların kaldırma anahtarları. Uygulamanın kendi
 *  klasöründe. Android'de yedeğe girmez (`allowBackup: false`), iPhone'da okuyucu iCloud yedeğini açtıysa girer. Anahtarlar
 *  `api.ts`'te, şifreli depoda. */
import { File, Paths } from 'expo-file-system';
import * as SecureStore from 'expo-secure-store';
import { Platform } from 'react-native';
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

/** Şifreli deponun öbür adları: görünüm (`tema.tsx`) ve yapay zekâ izni. */
export const LOOK = 'gorunum', CONSENT = 'yz-izni';

// iPhone'un şifreli deposu (Anahtar Zinciri) uygulama kaldırılınca silinmez: bu dosya yoksa uygulama yeni kurulmuştur,
// eski kurulumdan kalan oturum, görünüm ve izin sayılmaz, `api.session` siler.
const mark = () => new File(Paths.document, 'kurulu.txt');
export const NEW_ON_IPHONE = Platform.OS === 'ios' && !mark().exists;
export const markInstalled = () => { try { mark().write('1'); } catch { /* sonraki açılışta yeniden denenir */ } };

/** Sorunun yapay zekâ sağlayıcısına gitmesine verilen izin (iPhone, App Store kuralı 5.1.2(i)); sağlayıcı değişince `v` artar. */
let given = NEW_ON_IPHONE ? 0 : Number(SecureStore.getItem(CONSENT) ?? 0);
export const consented = (v: number) => given >= v;
export const consent = (v: number) => { given = v; SecureStore.setItemAsync(CONSENT, String(v)).catch(() => {}); };
