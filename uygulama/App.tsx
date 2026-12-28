/** Telefon uygulaması (S30.6): soru, akan cevap, Kaynaklar, konuşmalar, hesap. Plan `docs/s30-uygulama-plani.md`. */
import { useCallback, useEffect, useRef, useState } from 'react';
import { ActivityIndicator, Image, Keyboard, KeyboardAvoidingView, Linking, PanResponder, Platform, Pressable, ScrollView, Text, View, type ScrollViewInstance } from 'react-native';
import Constants from 'expo-constants';
import { StatusBar } from 'expo-status-bar';
import { SafeAreaProvider, useSafeAreaInsets } from 'react-native-safe-area-context';
import { ApiError, ask, getConfig, getConversation, getMe, hasKey, onSignedOut, session, type Config, type Given, type Question, type Where } from './src/api';
import type { Answer, Block, Turn } from './src/api-v1';
import { Settings } from './src/Ayarlar';
import { BlockView, Sources, Ui } from './src/Bloklar';
import { Drawer } from './src/Cekmece';
import { AnswerFoot } from './src/CevapAlti';
import { SignIn } from './src/Giris';
import { SourcePanel } from './src/KaynakPaneli';
import { SourceSheet } from './src/KaynakSayfasi';
import { M } from './src/metin';
import { Button, DialogHost, Icon, IconButton, ask as say } from './src/Parca';
import { LOGO, SidePanel } from './src/SolPanel';
import { Composer } from './src/SoruKutusu';
import { FONT, mix, ThemeProvider, useTheme } from './src/tema';
import { consent, consented, localTurns, saveLocalTurns } from './src/yerel';

type Entry = { key: string; question: string; blocks: Block[]; steps: string[]; status: string; answer?: Answer; error?: string; feedback?: Given | null };
type PageName = 'ayarlar' | 'giris' | 'kayit' | null;

// iPhone'un adresi App Store Connect'te uygulama kaydı açılınca belli olur (S31.4), o zamana kadar düğme görünmez
const STORE = Platform.OS === 'ios' ? '' : 'https://play.google.com/store/apps/details?id=org.ayinedar.app';
const VERSION = Constants.expoConfig?.version ?? '0';
/** "0.9.0" "0.10.0"'dan eskidir: parçalar sayı olarak karşılaştırılır. */
const older = (a: string, b: string) => {
  const [x, y] = [a, b].map((v) => v.split('.').map(Number));
  const i = [0, 1, 2].find((k) => (x[k] ?? 0) !== (y[k] ?? 0));
  return i !== undefined && (x[i] ?? 0) < (y[i] ?? 0);
};

let counter = 0;
const entry = (question: string, answer?: Answer, feedback: Given | null = null): Entry =>
  ({ key: String(++counter), question, blocks: answer?.blocks ?? [], steps: answer?.steps ?? [], status: '', answer, feedback });

export default function App() {
  return <SafeAreaProvider><ThemeProvider><Screen /><DialogHost /></ThemeProvider></SafeAreaProvider>;
}

function Screen() {
  const { c, dark, lang } = useTheme();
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
  const [title, setTitle] = useState('');                                 // saklanan konuşmanın adı
  const [page, setPage] = useState<PageName>(null);
  const [drawer, setDrawer] = useState<'sol' | 'sag' | null>(null);
  const [busy, setBusy] = useState(false);
  const [loading, setLoading] = useState(false);
  const running = useRef<AbortController | null>(null);
  const scroll = useRef<ScrollViewInstance>(null);
  const asked = useRef('');                       // son sorulanın anahtarı: altı boş bırakılır ki soru ekranın üstüne çıksın
  const [height, setHeight] = useState(0);
  const seen = useRef(new Set<string>());
  const open = useCallback((id: string) => setSource(id), []);

  const shuffle = (k: Config) => setExamples([...k.examples].sort(() => Math.random() - 0.5).slice(0, 4).map((e) => e.questions[Math.floor(Math.random() * e.questions.length)]));
  const readConfig = () => getConfig().then((k) => {
    setConfig(k);
    shuffle(k);
  }).catch(() => {});

  const show = (list: Entry[], id: string | null, name = '') => {
    running.current?.abort(); running.current = null; setBusy(false);
    for (const e of list) seen.current.add(e.key);            // açılan eski konuşmada kaydırılmaz
    setEntries(list); setConversation(id); setTitle(name);
    scroll.current?.scrollTo({ y: 0, animated: false });
  };
  const fresh = () => { setDrawer(null); show([], null); };

  const openConversation = async (id: string) => {
    setPage(null); setDrawer(null); setLoading(true);
    try {
      const got = await getConversation(id);
      show(got.turns.map((t) => entry(t.question, { ...t.answer, conversation: id, n: t.n },
        t.feedback === null ? null : { vote: t.feedback, id: t.feedback_id, note: t.note ?? '', shared: !!t.shared })), id, got.title);
    } catch (e) { say(e instanceof Error ? e.message : M.baglanti); }
    setLoading(false);
  };
  const openLocal = () => { setDrawer(null); show(localTurns().map((t) => entry(t.question, t.answer)), null); };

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
  /** iPhone: ilk sorudan önce sorunun kime gittiği söylenir, izin alınır (App Store kuralı 5.1.2(i)). İzin yoksa soru kutuda kalır. */
  const askConsent = async (raw: string) => {
    setText(raw); Keyboard.dismiss();
    const k = config ?? await getConfig().catch((e) => { say(e instanceof Error ? e.message : M.baglanti); return null; });
    const told = k?.ai_notice;
    if (!k || !told) return;
    if (!config) setConfig(k);
    if (consented(told.v)) { latest.current(raw); return; }                 // izin vardı, ayarlar yeni geldi
    say(M.izinBaslik, told.text, [
      { text: M.izinVer, press: () => { consent(told.v); latest.current(raw); } },
      { text: M.gizlilik, plain: true, press: () => { Linking.openURL(k.links.privacy).catch(() => {}); } },
      { text: M.vazgec },
    ]);
  };
  const submit = (raw: string) => {
    if (!raw.trim() || busy) return;
    if (Platform.OS === 'ios' && !(config?.ai_notice && consented(config.ai_notice.v))) askConsent(raw);
    else sendNow(raw);
  };
  const sendNow = (raw: string) => {
    const question = raw.trim();
    if (!question || busy) return;
    setText(''); Keyboard.dismiss();
    const base = entries.filter((e) => !e.error);
    const turns = base.flatMap((e) => (e.answer?.turn ? [e.answer.turn] : [])).slice(-(config?.max_turns ?? 12));
    if (detached) setTitle('');
    run(detached ? [] : base, { question, detailed, turns: detached ? [] : turns, conversation: conversation ?? undefined }, email);
  };

  const latest = useRef(sendNow);                                          // izin penceresi açıkken ekran yenilenmiş olabilir
  latest.current = sendNow;

  useEffect(() => { readConfig(); }, [lang]);                              // örnek sorular ve belgeler dile göre
  useEffect(() => {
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
  const openDrawer = (which: 'sol' | 'sag') => { Keyboard.dismiss(); setDrawer(which); };

  const answered = entries.flatMap(({ key, question, answer }) => (answer?.sources.length ? [{ key, question, answer }] : []));
  const count = new Set(answered.flatMap((a) => a.answer.sources.map((s) => s.id))).size;
  // yana kaydırma: sağa doğru konuşmalar, sola doğru Kaynaklar
  const hasSources = useRef(false);
  hasSources.current = count > 0;
  const right = useRef(false);                                              // jest başlayınca dx sıfırlanır, yön önceden alınır
  const swipe = useRef(PanResponder.create({
    onMoveShouldSetPanResponder: (_, g) => {
      right.current = g.dx > 0;
      return Math.abs(g.dx) > 30 && Math.abs(g.dx) > 3 * Math.abs(g.dy) && (right.current || hasSources.current);
    },
    onPanResponderGrant: () => openDrawer(right.current ? 'sol' : 'sag'),
  })).current;
  const name = title || entries[0]?.question || M.yeni;

  return (
    <View style={{ flex: 1, backgroundColor: c.bg }}>
      <StatusBar style={dark ? 'light' : 'dark'} />
      <KeyboardAvoidingView behavior="padding" style={{ flex: 1 }} importantForAccessibility={drawer ? 'no-hide-descendants' : 'auto'}>
        <View style={{ paddingTop: inset.top, borderBottomWidth: 1, borderColor: c.line }}>
          <View style={{ minHeight: 52, flexDirection: 'row', alignItems: 'center', paddingLeft: 4, paddingRight: 10 }}>
            <IconButton name="panel" color={c.muted} label={M.gecmis} press={() => openDrawer('sol')} />
            <Text accessibilityRole="header" numberOfLines={1} maxFontSizeMultiplier={1.4} style={{ flex: 1, fontFamily: FONT.arayuz, fontWeight: '600', fontSize: 16, color: c.text, paddingHorizontal: 4 }}>{name}</Text>
            {entries.length > 0 && <IconButton name="yaz" color={c.muted} label={M.yeni} press={fresh} />}
            {count > 0 && (
              <Pressable onPress={() => openDrawer('sag')} accessibilityRole="button" accessibilityLabel={`${M.kaynaklar}, ${count}`} android_ripple={{ color: c.soft }} hitSlop={{ top: 6, bottom: 6 }}
                style={{ minHeight: 36, flexDirection: 'row', alignItems: 'center', gap: 6, paddingLeft: 13, paddingRight: 8, borderRadius: 999, borderWidth: 1, borderColor: c.line, overflow: 'hidden' }}>
                <Text maxFontSizeMultiplier={1.3} style={{ fontFamily: FONT.arayuz, fontSize: 14.5, color: c.text }}>{M.kaynaklar}</Text>
                <View style={{ minWidth: 22, height: 22, paddingHorizontal: 5, borderRadius: 11, alignItems: 'center', justifyContent: 'center', backgroundColor: c.primary }}>
                  <Text allowFontScaling={false} style={{ fontFamily: FONT.arayuz, fontWeight: '600', fontSize: 12.5, color: c.onPrimary }}>{count}</Text>
                </View>
              </Pressable>
            )}
          </View>
        </View>
        <View style={{ flex: 1 }} {...swipe.panHandlers}>
          <ScrollView ref={scroll} onLayout={(ev) => { if (!height) setHeight(ev.nativeEvent.layout.height); }} style={{ flex: 1 }} keyboardShouldPersistTaps="handled" contentContainerStyle={{ paddingHorizontal: 16, paddingVertical: 14 }}>
            {loading && <ActivityIndicator color={c.primary} style={{ margin: 24 }} />}
            {!loading && entries.length === 0 && <Welcome examples={examples} notice={config?.notice} old={!!config && older(VERSION, config.min_version)} pick={submit} more={() => config && shuffle(config)} />}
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
        </View>
        <View style={{ paddingHorizontal: 12, paddingTop: 4, paddingBottom: Math.max(inset.bottom, 8) }}>
          <Composer text={text} setText={setText} hint={hint} busy={busy} send={() => submit(text)} detailed={detailed} setDetailed={setDetailed} maxLength={config?.max_question ?? 2000} />
          <Ui size={11.5} style={{ textAlign: 'center', marginTop: 7 }}>{M.uyari}</Ui>
        </View>
      </KeyboardAvoidingView>
      <Drawer side="left" open={drawer === 'sol'} close={() => setDrawer(null)} share={0.86} most={320} background={mix(c.bg, c.soft, 0.55)}>
        <SidePanel open={drawer === 'sol'} email={email} keeps={keeps} current={conversation} localOpen={!email && !conversation && entries.some((e) => e.answer)} close={() => setDrawer(null)} fresh={fresh} pick={openConversation} pickLocal={openLocal}
          removed={(id) => { if (id === conversation) show([], null); }} renamed={(id, t) => { if (id === conversation) setTitle(t); }} settings={() => openPage('ayarlar')} signIn={(register) => openPage(register ? 'kayit' : 'giris')} />
      </Drawer>
      <Drawer side="right" open={drawer === 'sag'} close={() => setDrawer(null)} share={0.92} most={420} background={c.card}>
        <SourcePanel answers={answered} open={open} close={() => setDrawer(null)} />
      </Drawer>
      <SourceSheet id={source} close={() => setSource(null)} open={open} />
      <Settings open={page === 'ayarlar'} close={() => setPage(null)} email={email} config={config} signIn={() => {
          if (Platform.OS !== 'ios') { setPage('giris'); return; }
          setPage(null);                                                    // iPhone kapanan sayfanın üstüne yenisini açmaz, kapanması beklenir
          setTimeout(() => setPage('giris'), 600);
        }} left={left} kept={setKeeps}
        wiped={() => { setPage(null); fresh(); }} />
      <SignIn open={page === 'giris' || page === 'kayit'} register={page === 'kayit'} close={() => setPage(null)} config={config} entered={entered} />
    </View>
  );
}

function Foot({ e, entries, i }: { e: Entry; entries: Entry[]; i: number }) {
  const a = e.answer!;
  const where: Where | null = a.conversation && a.n !== undefined ? { conversation: a.conversation, n: a.n } : a.turn ? { turn: a.turn } : null;
  if (!where) return null;
  const earlier: Turn[] | null = 'turn' in where ? entries.slice(0, i + 1).flatMap((x) => (x.answer?.turn ? [x.answer.turn] : [])) : null;
  return <AnswerFoot last={i === entries.length - 1} where={where} question={e.question} given={e.feedback ?? null} earlier={earlier} index={i} />;
}

function Welcome({ examples, notice, old, pick, more }: { examples: string[]; notice?: string | null; old: boolean; pick: (q: string) => void; more: () => void }) {
  const { c, dark } = useTheme();
  return (
    <View>
      {old && (
        <View style={{ padding: 14, borderRadius: 12, backgroundColor: c.warnBg, marginBottom: 10 }}>
          <Ui size={14.5} color={c.warn}>{M.eskiSurum}</Ui>
          {!!STORE && <Button label={M.guncelle} press={() => { Linking.openURL(STORE).catch(() => {}); }} style={{ marginTop: 10 }} />}
        </View>
      )}
      {!!notice && <View style={{ padding: 14, borderRadius: 12, backgroundColor: c.warnBg }}><Ui size={14.5} color={c.warn}>{notice}</Ui></View>}
      <View style={{ alignItems: 'center', paddingTop: 26 }}>
        <Image source={dark ? LOGO.dark : LOGO.light} style={{ width: 104, height: 104 }} accessible={false} />
        <Text accessibilityRole="header" style={{ fontFamily: FONT.ad, fontSize: 29, lineHeight: 35, color: c.text, textAlign: 'center', marginTop: 12 }}>{M.karsilama}</Text>
        <Ui size={15} style={{ textAlign: 'center', marginTop: 8, maxWidth: 360 }}>{M.karsilamaAlt}</Ui>
        {examples.length > 0 && (
          <Pressable onPress={more} accessibilityRole="button" style={{ minHeight: 48, flexDirection: 'row', alignItems: 'center', gap: 7, marginTop: 8, paddingHorizontal: 12 }}>
            <Icon name="yenile" size={16} color={c.muted} /><Ui>{M.baskaOrnek}</Ui>
          </Pressable>
        )}
      </View>
      {examples.map((q) => (
        <Pressable key={q} onPress={() => pick(q)} android_ripple={{ color: c.soft }} accessibilityRole="button" style={{ paddingHorizontal: 16, paddingVertical: 13, borderRadius: 14, borderWidth: 1, borderColor: c.line, marginBottom: 9, overflow: 'hidden' }}>
          <Ui size={15} color={c.text}>{q}</Ui>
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
      <View style={{ alignSelf: 'flex-end', maxWidth: '86%', backgroundColor: c.mark, borderRadius: 14, borderBottomRightRadius: 3, paddingHorizontal: 14, paddingVertical: 9, marginBottom: 10 }}>
        <Ui size={16 * scale} color={c.text}>{e.question}</Ui>
      </View>
      {e.steps.length > 0 && !!e.answer && (
        <Pressable onPress={() => setSteps(!steps)} accessibilityRole="button" accessibilityState={{ expanded: steps }} style={{ minHeight: 40, flexDirection: 'row', alignItems: 'center', gap: 7 }}>
          <Icon name={steps ? 'asagi' : 'ileri'} size={13} color={c.muted} /><Ui size={13.5}>{M.adimlar(e.steps.length)}</Ui>
        </Pressable>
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
