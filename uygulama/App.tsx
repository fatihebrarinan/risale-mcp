/** S30.5 prototipi: soru, akan cevap, Kaynaklar, kaynak sayfası. Hesapsız çalışır. */
import { useCallback, useEffect, useRef, useState } from 'react';
import { ActivityIndicator, Keyboard, KeyboardAvoidingView, Pressable, ScrollView, Text, TextInput, View, type ScrollViewInstance } from 'react-native';
import { StatusBar } from 'expo-status-bar';
import { SafeAreaProvider, useSafeAreaInsets } from 'react-native-safe-area-context';
import { ApiError, ask, getConfig } from './src/api';
import type { Answer, Block } from './src/api-v1';
import { BlockView, Sources, Ui, useScript } from './src/Bloklar';
import { SourceSheet } from './src/KaynakSayfasi';
import { M } from './src/metin';
import samples from './src/ornekler.json';
import { FONT, ThemeProvider, useTheme } from './src/tema';

type Entry = { question: string; blocks: Block[]; steps: string[]; status: string; answer?: Answer; error?: string };

export default function App() {
  return <SafeAreaProvider><ThemeProvider><Screen /></ThemeProvider></SafeAreaProvider>;
}

function Screen() {
  const { c, dark, scale, nextScale } = useTheme();
  const inset = useSafeAreaInsets();
  const [entries, setEntries] = useState<Entry[]>([]);
  const [text, setText] = useState('');
  const [detailed, setDetailed] = useState(false);
  const [examples, setExamples] = useState<string[]>([]);
  const [source, setSource] = useState<string | null>(null);
  const running = useRef<AbortController | null>(null);
  const [busy, setBusy] = useState(false);
  const scroll = useRef<ScrollViewInstance>(null);
  const tops = useRef<number[]>([]);
  const open = useCallback((id: string) => setSource(id), []);

  useEffect(() => {
    getConfig().then((k) => setExamples([...k.examples].sort(() => Math.random() - 0.5).slice(0, 4)
      .map((e) => e.questions[Math.floor(Math.random() * e.questions.length)]))).catch(() => {});
  }, []);

  const submit = async (question: string) => {
    const q = question.trim();
    if (!q || busy) return;
    const at = entries.length;
    const turns = entries.flatMap((e) => (e.answer?.turn ? [e.answer.turn] : []));
    const change = (f: (e: Entry) => Entry) => setEntries((all) => all.map((e, i) => (i === at ? f(e) : e)));
    const stop = running.current = new AbortController();
    setEntries([...entries, { question: q, blocks: [], steps: [], status: '' }]);
    setText(''); setBusy(true); Keyboard.dismiss();
    try {
      const answer = await ask(q, detailed, turns, {
        status: (t, step) => change((e) => ({ ...e, status: t, steps: step ? [...e.steps, t] : e.steps })),
        block: (i, count, block) => change((e) => { const blocks = e.blocks.slice(0, count); blocks[i] = block; return { ...e, blocks }; }),
        reset: () => change((e) => ({ ...e, blocks: [] })),
        offline: () => change((e) => ({ ...e, status: M.baglaniyor })),
      }, stop.signal);
      change((e) => ({ ...e, answer, blocks: answer.blocks, status: '' }));
    } catch (e) {
      if (!stop.signal.aborted) change((x) => ({ ...x, status: '', error: e instanceof ApiError ? e.message : M.kayip }));
    } finally {
      if (running.current === stop) { running.current = null; setBusy(false); }
    }
  };
  const fresh = () => { running.current?.abort(); running.current = null; setBusy(false); tops.current = []; setEntries([]); };
  const showSample = (i: number) => {
    const s = samples[i] as unknown as { question: string; answer: Answer };
    setEntries([{ question: s.question, blocks: s.answer.blocks, steps: [], status: '', answer: s.answer }]);
  };

  return (
    <KeyboardAvoidingView behavior="padding" style={{ flex: 1, backgroundColor: c.bg }}>
      <StatusBar style={dark ? 'light' : 'dark'} />
      <View style={{ paddingTop: inset.top, paddingHorizontal: 8, flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', borderBottomWidth: 1, borderColor: c.line }}>
        <Text style={{ fontFamily: FONT.ad, fontSize: 22, color: c.text, padding: 10 }}>{M.ad}</Text>
        <View style={{ flexDirection: 'row' }}>
          <Pressable onPress={nextScale} accessibilityLabel={M.yaziBoyu} style={{ padding: 14 }}><Ui size={16} bold color={c.primary}>{`Aa ${Math.round(scale * 100)}`}</Ui></Pressable>
          {entries.length > 0 && <Pressable onPress={fresh} style={{ padding: 14 }}><Ui size={15} bold color={c.primary}>{M.yeni}</Ui></Pressable>}
        </View>
      </View>
      <ScrollView ref={scroll} style={{ flex: 1 }} keyboardShouldPersistTaps="handled" contentContainerStyle={{ paddingHorizontal: 16, paddingVertical: 14 }}>
        {entries.length === 0 && <Welcome examples={examples} pick={submit} showSample={showSample} />}
        {entries.map((e, i) => (
          <View key={i} onLayout={(ev) => {
            const first = tops.current[i] === undefined;
            tops.current[i] = ev.nativeEvent.layout.y;
            if (first && i > 0) scroll.current?.scrollTo({ y: ev.nativeEvent.layout.y - 8, animated: true });
          }}>
            <EntryView e={e} open={open} last={i === entries.length - 1} retry={() => { setEntries(entries.slice(0, i)); setText(e.question); }} />
          </View>
        ))}
      </ScrollView>
      <View style={{ padding: 10, paddingBottom: Math.max(inset.bottom, 10), borderTopWidth: 1, borderColor: c.line, backgroundColor: c.card }}>
        <View style={{ flexDirection: 'row', alignItems: 'flex-end', gap: 8 }}>
          <TextInput value={text} onChangeText={setText} multiline maxLength={2000} placeholder={entries.length ? M.devam : M.kutu} placeholderTextColor={c.muted}
            style={{ flex: 1, maxHeight: 140, minHeight: 46, paddingHorizontal: 14, paddingVertical: 11, borderRadius: 14, backgroundColor: c.soft, color: c.text, fontFamily: FONT.arayuz, fontSize: 16 }} />
          <Pressable onPress={() => submit(text)} disabled={busy || !text.trim()} accessibilityRole="button"
            style={{ height: 46, minWidth: 64, borderRadius: 14, alignItems: 'center', justifyContent: 'center', backgroundColor: c.primary, opacity: busy || !text.trim() ? 0.45 : 1 }}>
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
    </KeyboardAvoidingView>
  );
}

function Welcome({ examples, pick, showSample }: { examples: string[]; pick: (q: string) => void; showSample: (i: number) => void }) {
  const { c } = useTheme();
  const text = useScript()('latin', 19);
  const row = { padding: 14, borderRadius: 12, borderWidth: 1, borderColor: c.line, backgroundColor: c.card, marginTop: 8 };
  return (
    <View>
      <Text style={[text, { marginTop: 18 }]}>{M.karsilama}</Text>
      <Ui size={13} style={{ marginTop: 6 }}>{M.uyari}</Ui>
      {examples.length > 0 && <Ui bold style={{ marginTop: 24 }}>{M.ornekSorular}</Ui>}
      {examples.map((q) => <Pressable key={q} onPress={() => pick(q)} android_ripple={{ color: c.soft }} style={row}><Ui size={15.5} color={c.text}>{q}</Ui></Pressable>)}
      <Ui bold style={{ marginTop: 24 }}>{M.hazirCevaplar}</Ui>
      {samples.map((s, i) => <Pressable key={i} onPress={() => showSample(i)} android_ripple={{ color: c.soft }} style={row}><Ui size={15.5} color={c.text}>{s.question}</Ui></Pressable>)}
    </View>
  );
}

function EntryView({ e, open, last, retry }: { e: Entry; open: (id: string) => void; last: boolean; retry: () => void }) {
  const { c, scale } = useTheme();
  const [steps, setSteps] = useState(false);
  const sources = e.answer?.sources ?? [];
  return (
    <View style={{ marginBottom: 28 }}>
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
