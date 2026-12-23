/** Telefon uygulaması (S30.6): soru, akan cevap, Kaynaklar, konuşmalar, hesap. Plan `docs/s30-uygulama-plani.md`. */
import { useCallback, useEffect, useRef, useState } from 'react';
import { ActivityIndicator, Keyboard, KeyboardAvoidingView, Linking, Pressable, ScrollView, Text, TextInput, View, type ScrollViewInstance } from 'react-native';
import Constants from 'expo-constants';
import { StatusBar } from 'expo-status-bar';
import { SafeAreaProvider, useSafeAreaInsets } from 'react-native-safe-area-context';
import { ApiError, ask, getConfig, getConversation, getMe, hasKey, onSignedOut, session, type Config, type Question, type Vote, type Where } from './src/api';
import type { Answer, Block, Turn } from './src/api-v1';
import { Settings } from './src/Ayarlar';
import { BlockView, Sources, Ui, useScript } from './src/Bloklar';
import { AnswerFoot } from './src/CevapAlti';
import { History } from './src/Gecmis';
import { SignIn } from './src/Giris';
import { SourceSheet } from './src/KaynakSayfasi';
import { M } from './src/metin';
import { Button, DialogHost, IconButton, ask as say } from './src/Parca';
import { FONT, ThemeProvider, useTheme } from './src/tema';
import { localTurns, saveLocalTurns } from './src/yerel';

type Entry = { key: string; question: string; blocks: Block[]; steps: string[]; status: string; answer?: Answer; error?: string; feedback?: Vote | null };
type PageName = 'gecmis' | 'ayarlar' | 'giris' | null;

const STORE = 'https://play.google.com/store/apps/details?id=org.ayinedar.app';
const VERSION = Constants.expoConfig?.version ?? '0';
/** "0.9.0" "0.10.0"'dan eskidir: parçalar sayı olarak karşılaştırılır. */
const older = (a: string, b: string) => {
  const [x, y] = [a, b].map((v) => v.split('.').map(Number));
  const i = [0, 1, 2].find((k) => (x[k] ?? 0) !== (y[k] ?? 0));
  return i !== undefined && (x[i] ?? 0) < (y[i] ?? 0);
};

let counter = 0;
const entry = (question: string, answer?: Answer, feedback: Vote | null = null): Entry =>
  ({ key: String(++counter), question, blocks: answer?.blocks ?? [], steps: answer?.steps ?? [], status: '', answer, feedback });

export default function App() {
  return <SafeAreaProvider><ThemeProvider><Screen /><DialogHost /></ThemeProvider></SafeAreaProvider>;
}

function Screen() {
  const { c, dark } = useTheme();
  const inset = useSafeAreaInsets();
  const [entries, setEntries] = useState<Entry[]>([]);
  const [conversation, setConversation] = useState<string | null>(null);   // hesapta saklanan konuşma
  const [email, setEmail] = useState<string | null>(null);
  const [keeps, setKeeps] = useState(true);                                // hesabın saklama ayarı
  const [text, setText] = useState('');
  const [detailed, setDetailed] = useState(false);
  const [config, setConfig] = useState<Config | null>(null);
  const [examples, setExamples] = useState<string[]>([]);
  const [source, setSource] = useState<string | null>(null);
  const [page, setPage] = useState<PageName>(null);
  const [busy, setBusy] = useState(false);
  const [loading, setLoading] = useState(false);
  const running = useRef<AbortController | null>(null);
  const scroll = useRef<ScrollViewInstance>(null);
  const asked = useRef('');                       // son sorulanın anahtarı: altı boş bırakılır ki soru ekranın üstüne çıksın
  const [height, setHeight] = useState(0);
  const seen = useRef(new Set<string>());
  const open = useCallback((id: string) => setSource(id), []);

  const readConfig = () => getConfig().then((k) => {
    setConfig(k);
    setExamples([...k.examples].sort(() => Math.random() - 0.5).slice(0, 4).map((e) => e.questions[Math.floor(Math.random() * e.questions.length)]));
  }).catch(() => {});

  const show = (list: Entry[], id: string | null) => {
    running.current?.abort(); running.current = null; setBusy(false);
    for (const e of list) seen.current.add(e.key);            // açılan eski konuşmada kaydırılmaz
    setEntries(list); setConversation(id);
    scroll.current?.scrollTo({ y: 0, animated: false });
  };
  const fresh = () => show([], null);

  const openConversation = async (id: string) => {
    setPage(null); setLoading(true);
    try {
      const got = await getConversation(id);
      show(got.turns.map((t) => entry(t.question, { ...t.answer, conversation: id, n: t.n }, t.feedback)), id);
    } catch (e) { say(e instanceof Error ? e.message : M.baglanti); }
    setLoading(false);
  };
  const openLocal = () => { setPage(null); show(localTurns().map((t) => entry(t.question, t.answer)), null); };

  /** Soruyu sorar; `q` null ise süren ya da uygulama kapanınca alınamayan cevabı alır. */
  const run = async (base: Entry[], q: Question | null, account: string | null) => {
    const stop = running.current = new AbortController();
    let mine = q ? entry(q.question) : null;
    const change = (f: (e: Entry) => Entry) => setEntries((all) => all.map((e) => (e.key === mine?.key ? f(e) : e)));
    if (mine) { asked.current = mine.key; setEntries([...base, mine]); }
    setBusy(true);
    try {
      const answer = await ask(q, {
        job: (question) => { if (!mine) { mine = entry(question); setEntries([...base, mine]); } },
        status: (t, step) => change((e) => ({ ...e, status: t, steps: step ? [...e.steps, t] : e.steps })),
        block: (i, count, block) => change((e) => { const blocks = e.blocks.slice(0, count); blocks[i] = block; return { ...e, blocks }; }),
        reset: () => change((e) => ({ ...e, blocks: [] })),
        offline: () => change((e) => ({ ...e, status: M.baglaniyor })),
      }, stop.signal);
      if (!answer || !mine || stop.signal.aborted) return;
      if (!q && answer.conversation) { await openConversation(answer.conversation); return; }   // öncesiyle birlikte
      const { key, question } = mine;
      change((e) => ({ ...e, answer, blocks: answer.blocks, steps: answer.steps.length ? answer.steps : e.steps, status: '' }));
      setConversation(answer.conversation ?? null);
      if (!account) saveLocalTurns([...base, { ...entry(question, answer), key }].flatMap((e) => (e.answer ? [{ question: e.question, answer: e.answer }] : [])));
    } catch (e) {
      if (!stop.signal.aborted && mine) change((x) => ({ ...x, status: '', error: e instanceof ApiError ? e.message : M.kayip }));
    } finally {
      if (running.current === stop) { running.current = null; setBusy(false); }
    }
  };
  // Saklama açık hesapta ekrandaki konuşma saklanmamışsa (hesapsızken sorulmuş) sunucu öncesini bağlama almaz: soru yeni
  // konuşma başlatır, ekran da öyle gösterir.
  const detached = !!email && keeps && !conversation && !busy && entries.some((e) => e.answer);
  const hint = detached ? M.yeniOlur : entries.length ? M.devam : M.kutu;
  const submit = (raw: string) => {
    const question = raw.trim();
    if (!question || busy) return;
    setText(''); Keyboard.dismiss();
    const base = entries.filter((e) => !e.error);
    const turns = base.flatMap((e) => (e.answer?.turn ? [e.answer.turn] : [])).slice(-(config?.max_turns ?? 12));
    run(detached ? [] : base, { question, detailed, turns: detached ? [] : turns, conversation: conversation ?? undefined }, email);
  };

  useEffect(() => {
    readConfig();
    onSignedOut(() => { setEmail(null); setConversation(null); say(M.oturumKapandi); });
    (async () => {
      const who = await session().catch(() => null);
      setEmail(who);
      if (await hasKey()) await run(who ? [] : localTurns().map((t) => entry(t.question, t.answer)), null, who);
    })();
  }, []);

  useEffect(() => { if (email) getMe().then((m) => setKeeps(m.keep), () => {}); }, [email]);

  const entered = (who: string) => { setEmail(who); setPage(null); fresh(); if (!config) readConfig(); };
  const left = () => { setEmail(null); setPage(null); fresh(); };
  const openPage = (name: PageName) => { Keyboard.dismiss(); if (!config) readConfig(); setPage(name); };
  const maxLength = config?.max_question ?? 2000;

  return (
    <KeyboardAvoidingView behavior="padding" style={{ flex: 1, backgroundColor: c.bg }}>
      <StatusBar style={dark ? 'light' : 'dark'} />
      <View style={{ paddingTop: inset.top, paddingHorizontal: 4, flexDirection: 'row', alignItems: 'center', borderBottomWidth: 1, borderColor: c.line }}>
        <IconButton name="gecmis" label={M.gecmis} press={() => openPage('gecmis')} />
        <Text accessibilityRole="header" numberOfLines={1} maxFontSizeMultiplier={1.4} style={{ flex: 1, fontFamily: FONT.ad, fontSize: 22, color: c.text, paddingHorizontal: 6 }}>{M.ad}</Text>
        {entries.length > 0 && <IconButton name="yeni" label={M.yeni} press={fresh} />}
        <IconButton name="ayar" label={M.ayarlar} press={() => openPage('ayarlar')} />
      </View>
      <ScrollView ref={scroll} onLayout={(ev) => { if (!height) setHeight(ev.nativeEvent.layout.height); }} style={{ flex: 1 }} keyboardShouldPersistTaps="handled" contentContainerStyle={{ paddingHorizontal: 16, paddingVertical: 14 }}>
        {loading && <ActivityIndicator color={c.primary} style={{ margin: 24 }} />}
        {!loading && entries.length === 0 && <Welcome examples={examples} notice={config?.notice} old={!!config && older(VERSION, config.min_version)} pick={submit} />}
        {!loading && entries.map((e, i) => (
          <View key={e.key} style={i > 0 && i === entries.length - 1 && e.key === asked.current ? { minHeight: height - 28 } : undefined} onLayout={(ev) => {
            const first = !seen.current.has(e.key);
            seen.current.add(e.key);
            if (first && i > 0) scroll.current?.scrollTo({ y: ev.nativeEvent.layout.y - 8, animated: true });
          }}>
            <EntryView e={e} open={open} last={i === entries.length - 1} retry={() => { setEntries(entries.slice(0, i)); setText(e.question); }} />
            {e.answer && <Foot e={e} entries={entries} i={i} />}
          </View>
        ))}
      </ScrollView>
      <View style={{ padding: 10, paddingBottom: Math.max(inset.bottom, 10), borderTopWidth: 1, borderColor: c.line, backgroundColor: c.card }}>
        <View style={{ flexDirection: 'row', alignItems: 'flex-end', gap: 8 }}>
          <TextInput value={text} onChangeText={setText} multiline maxLength={maxLength} placeholder={hint} placeholderTextColor={c.muted} cursorColor={c.primary} selectionColor={c.primary} accessibilityLabel={hint}
            style={{ flex: 1, maxHeight: 140, minHeight: 46, paddingHorizontal: 14, paddingVertical: 11, borderRadius: 14, backgroundColor: c.soft, color: c.text, fontFamily: FONT.arayuz, fontSize: 16 }} />
          <Pressable onPress={() => submit(text)} disabled={busy || !text.trim()} accessibilityRole="button" accessibilityLabel={M.sor} accessibilityState={{ disabled: busy || !text.trim(), busy }}
            style={{ minHeight: 46, minWidth: 64, paddingHorizontal: 12, borderRadius: 14, alignItems: 'center', justifyContent: 'center', backgroundColor: c.primary, opacity: busy || !text.trim() ? 0.45 : 1 }}>
            {busy ? <ActivityIndicator color={c.onPrimary} /> : <Ui size={16} bold color={c.onPrimary}>{M.sor}</Ui>}
          </Pressable>
        </View>
        <View style={{ flexDirection: 'row', alignItems: 'center', marginTop: 6 }}>
          {[false, true].map((d) => (
            <Pressable key={String(d)} onPress={() => setDetailed(d)} accessibilityRole="radio" accessibilityState={{ checked: detailed === d }}
              style={{ paddingHorizontal: 12, paddingVertical: 7, borderRadius: 10, backgroundColor: detailed === d ? c.mark : 'transparent' }}>
              <Ui bold={detailed === d} color={detailed === d ? c.primary : c.muted}>{d ? M.ayrintili : M.ozlu}</Ui>
            </Pressable>
          ))}
        </View>
      </View>
      <SourceSheet id={source} close={() => setSource(null)} open={open} />
      <History open={page === 'gecmis'} close={() => setPage(null)} email={email} pick={openConversation} pickLocal={openLocal}
        removed={(id) => { if (id === conversation) fresh(); }} signIn={() => setPage('giris')} />
      <Settings open={page === 'ayarlar'} close={() => setPage(null)} email={email} config={config} signIn={() => setPage('giris')} left={left} kept={setKeeps}
        wiped={() => { setPage(null); fresh(); }} />
      <SignIn open={page === 'giris'} close={() => setPage(null)} config={config} entered={entered} />
    </KeyboardAvoidingView>
  );
}

function Foot({ e, entries, i }: { e: Entry; entries: Entry[]; i: number }) {
  const a = e.answer!;
  const where: Where | null = a.conversation && a.n !== undefined ? { conversation: a.conversation, n: a.n } : a.turn ? { turn: a.turn } : null;
  if (!where) return null;
  const earlier: Turn[] | null = 'turn' in where ? entries.slice(0, i + 1).flatMap((x) => (x.answer?.turn ? [x.answer.turn] : [])) : null;
  return <AnswerFoot where={where} question={e.question} voted={e.feedback ?? null} earlier={earlier} index={i} />;
}

function Welcome({ examples, notice, old, pick }: { examples: string[]; notice?: string | null; old: boolean; pick: (q: string) => void }) {
  const { c } = useTheme();
  const text = useScript()('latin', 19);
  return (
    <View>
      {old && (
        <View style={{ padding: 14, borderRadius: 12, backgroundColor: c.warnBg, marginBottom: 10 }}>
          <Ui size={14.5} color={c.warn}>{M.eskiSurum}</Ui>
          <Button label={M.guncelle} press={() => { Linking.openURL(STORE).catch(() => {}); }} style={{ marginTop: 10 }} />
        </View>
      )}
      {!!notice && <View style={{ padding: 14, borderRadius: 12, backgroundColor: c.warnBg }}><Ui size={14.5} color={c.warn}>{notice}</Ui></View>}
      <Text style={[text, { marginTop: 18 }]}>{M.karsilama}</Text>
      <Ui size={13} style={{ marginTop: 6 }}>{M.uyari}</Ui>
      {examples.length > 0 && <Ui bold style={{ marginTop: 24 }}>{M.ornekSorular}</Ui>}
      {examples.map((q) => (
        <Pressable key={q} onPress={() => pick(q)} android_ripple={{ color: c.soft }} accessibilityRole="button" style={{ padding: 14, borderRadius: 12, borderWidth: 1, borderColor: c.line, backgroundColor: c.card, marginTop: 8 }}>
          <Ui size={15.5} color={c.text}>{q}</Ui>
        </Pressable>
      ))}
    </View>
  );
}

function EntryView({ e, open, last, retry }: { e: Entry; open: (id: string) => void; last: boolean; retry: () => void }) {
  const { c, scale } = useTheme();
  const [steps, setSteps] = useState(false);
  const sources = e.answer?.sources ?? [];
  return (
    <View style={{ marginBottom: 6 }}>
      <View style={{ alignSelf: 'flex-end', maxWidth: '88%', backgroundColor: c.mark, borderRadius: 16, borderBottomRightRadius: 4, paddingHorizontal: 14, paddingVertical: 9, marginBottom: 10 }}>
        <Ui size={16 * scale} color={c.text}>{e.question}</Ui>
      </View>
      {e.steps.length > 0 && !!e.answer && (
        <Pressable onPress={() => setSteps(!steps)} style={{ paddingVertical: 8 }}><Ui size={13}>{`${steps ? '▾' : '▸'}  ${M.adimlar(e.steps.length)}`}</Ui></Pressable>
      )}
      {(steps || !e.answer) && e.steps.slice(0, e.answer ? undefined : -1).map((s, i) => <Ui key={i} size={13}>{`·  ${s}`}</Ui>)}
      {!e.answer && !e.error && (
        <View style={{ flexDirection: 'row', gap: 10, alignItems: 'center', marginVertical: 8 }} accessibilityLiveRegion="polite">
          <ActivityIndicator size="small" color={c.primary} /><Ui style={{ flex: 1 }}>{e.status || '…'}</Ui>
        </View>
      )}
      {e.blocks.map((b, i) => <BlockView key={i} b={b} sources={sources} open={open} />)}
      {!!e.answer?.corrected && <Ui size={12.5}>{M.duzeltildi}</Ui>}
      {e.answer && <Sources answer={e.answer} open={open} />}
      {!!e.error && (
        <View style={{ padding: 14, borderRadius: 12, backgroundColor: c.badBg }}>
          <Ui size={15} color={c.bad}>{e.error}</Ui>
          {last && <Pressable onPress={retry} style={{ paddingTop: 12 }}><Ui bold color={c.bad}>{M.yeniden}</Ui></Pressable>}
        </View>
      )}
    </View>
  );
}
