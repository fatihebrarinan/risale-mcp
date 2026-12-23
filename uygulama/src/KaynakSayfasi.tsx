/** Alttan açılan kaynak: adres, alıntı işaretli, öncesi ve devamı, Arapçanın Türkçesi. */
import { useEffect, useRef, useState } from 'react';
import { ActivityIndicator, Modal, Pressable, ScrollView, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { getText, translate } from './api';
import type { Passage, Sentence } from './api-v1';
import { Spans, Ui, useScript } from './Bloklar';
import { M } from './metin';
import { useTheme } from './tema';

const message = (e: unknown) => (e instanceof Error ? e.message : M.baglanti);

export function SourceSheet({ id, close, open }: { id: string | null; close: () => void; open: (id: string) => void }) {
  const { c } = useTheme();
  const inset = useSafeAreaInsets();
  const [full, setFull] = useState(false);
  useEffect(() => { if (!id) setFull(false); }, [id]);
  return (
    <Modal visible={!!id} transparent animationType="slide" onRequestClose={close} statusBarTranslucent navigationBarTranslucent>
      <View style={{ flex: 1, justifyContent: 'flex-end' }}>
        <Pressable style={{ flex: 1, backgroundColor: '#0006' }} onPress={close} accessibilityLabel={M.kapat} />
        <View style={{ height: full ? '100%' : '72%', paddingTop: full ? inset.top : 0, backgroundColor: c.bg, borderTopLeftRadius: full ? 0 : 18, borderTopRightRadius: full ? 0 : 18, overflow: 'hidden' }}>
          <View style={{ flexDirection: 'row', justifyContent: 'space-between', paddingHorizontal: 8 }}>
            <Pressable onPress={() => setFull(!full)} style={{ padding: 14 }}><Ui bold color={c.primary}>{full ? M.kucult : M.buyut}</Ui></Pressable>
            <Pressable onPress={close} style={{ padding: 14 }}><Ui bold color={c.primary}>{M.kapat}</Ui></Pressable>
          </View>
          {id && <Reader key={id} id={id} open={open} bottom={inset.bottom} />}
        </View>
      </View>
    </Modal>
  );
}

function Reader({ id, open, bottom }: { id: string; open: (id: string) => void; bottom: number }) {
  const { c } = useTheme();
  const [data, setData] = useState<Passage | null>(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState('');
  const [turkish, setTurkish] = useState<Record<string, { label: string; text: string }>>({});
  const alive = useRef(true);

  const run = async (what: string, work: () => Promise<void>) => {
    setBusy(what); setError('');
    try { await work(); } catch (e) { if (alive.current) setError(message(e)); }
    if (alive.current) setBusy('');
  };
  const load = () => run('load', async () => { const d = await getText(id); if (alive.current) setData(d); });
  useEffect(() => { alive.current = true; load(); return () => { alive.current = false; }; }, []);

  const more = (dir: 'before' | 'after') => run(dir, async () => {
    if (!data) return;
    const known = data.sentences.filter((s) => s.id);
    const edge = dir === 'before' ? known[0] : known[known.length - 1];
    if (!edge?.id) return;
    const next = await getText(edge.id, dir);
    const seen = new Set(data.sentences.map((s) => s.id));
    const fresh = next.sentences.filter((s) => !seen.has(s.id)).map((s) => ({ ...s, target: false }));
    if (!alive.current) return;
    setData(dir === 'before'
      ? { ...data, sentences: [...fresh, ...data.sentences], more_before: next.more_before && fresh.length > 0 }
      : { ...data, sentences: [...data.sentences, ...fresh], more_after: next.more_after && fresh.length > 0 });
  });
  // önce işaretli cümleler, onlar çevrilmişse görünenlerin kalanı
  const waiting = (data?.sentences ?? []).filter((s) => s.translatable && s.id && !s.translation && !turkish[s.id]);
  const first = waiting.filter((s) => s.target);
  const toTranslate = (first.length ? first : waiting).slice(0, 8).map((s) => s.id!);
  const doTranslate = () => run('tr', async () => {
    const got = await translate(toTranslate);
    if (alive.current) setTurkish((t) => ({ ...t, ...Object.fromEntries(got.translations.map((x) => [x.id, x])) }));
  });

  if (!data) {
    return (
      <View style={{ padding: 24, gap: 12 }}>
        {error ? <><Ui color={c.bad}>{error}</Ui><Pressable onPress={load} style={{ paddingVertical: 10 }}><Ui bold color={c.primary}>{M.yeniden}</Ui></Pressable></> : <ActivityIndicator color={c.primary} />}
      </View>
    );
  }
  return (
    <ScrollView contentContainerStyle={{ paddingHorizontal: 18, paddingBottom: bottom + 28 }}>
      <Ui size={12}>{M.katman[data.layer]}</Ui>
      <Ui size={15} bold color={c.text}>{data.ref}</Ui>
      {!!data.note && <Ui size={13}>{data.note}</Ui>}
      {data.published && <Pressable onPress={() => open(data.published!.id)} style={{ paddingVertical: 10 }}><Ui bold color={c.primary}>{data.published.ref}</Ui></Pressable>}
      {data.more_before && <More label={M.once} busy={busy === 'before'} press={() => more('before')} />}
      {paragraphs(data.sentences).map((group, i) => <Paragraph key={group[0].id ?? i} group={group} turkish={turkish} open={open} />)}
      {toTranslate.length > 0 && <More label={first.length || !Object.keys(turkish).length ? M.turkcesi : M.kalaninTurkcesi} busy={busy === 'tr'} press={doTranslate} />}
      {!!error && <Ui color={c.bad}>{error}</Ui>}
      {data.more_after && <More label={M.sonra} busy={busy === 'after'} press={() => more('after')} />}
    </ScrollView>
  );
}

function More({ label, busy, press }: { label: string; busy: boolean; press: () => void }) {
  const { c } = useTheme();
  return (
    <Pressable onPress={press} disabled={busy} accessibilityRole="button" android_ripple={{ color: c.soft }}
      style={{ marginVertical: 8, padding: 12, borderRadius: 10, borderWidth: 1, borderColor: c.line, alignItems: 'center' }}>
      {busy ? <ActivityIndicator color={c.primary} /> : <Ui bold color={c.primary}>{label}</Ui>}
    </Pressable>
  );
}

/** Aynı paragrafın cümleleri birlikte akar, yazısı değişince (Türkçe metindeki Arapça blok) ayrılır. */
function paragraphs(all: Sentence[]): Sentence[][] {
  const out: Sentence[][] = [];
  for (const s of all) {
    const last = out[out.length - 1]?.[0];
    if (last && s.paragraph && last.paragraph === s.paragraph && last.script === s.script && !s.heading) out[out.length - 1].push(s);
    else out.push([s]);
  }
  return out;
}

function Paragraph({ group, turkish, open }: { group: Sentence[]; turkish: Record<string, { label: string; text: string }>; open: (id: string) => void }) {
  const { c } = useTheme();
  const script = useScript();
  const under = group.flatMap((s) => {
    const tr = s.translation ?? (s.id ? turkish[s.id] : undefined);
    return [...(s.refs ?? []).map((text) => ({ label: '', text })), ...(s.notes ?? []), ...(tr ? [tr] : [])];
  });
  return (
    <View style={{ marginTop: 10 }}>
      {!!group[0].heading && <Ui size={14} bold color={c.text} style={{ marginBottom: 4 }}>{group[0].heading}</Ui>}
      <Text selectable style={script(group[0].script)}>
        {group.map((s, i) => (
          <Text key={s.id ?? i} style={s.target ? { backgroundColor: c.mark } : undefined}>
            {s.spans ? <Spans spans={s.spans} open={open} /> : s.text}{i < group.length - 1 ? ' ' : ''}
          </Text>
        ))}
      </Text>
      {under.map((u, i) => (
        <View key={i} style={{ marginTop: 6, paddingLeft: 12, borderLeftWidth: 2, borderColor: c.line }}>
          {!!u.label && <Ui size={12}>{u.label}</Ui>}
          <Text selectable style={[script('latin', 15), !u.label && { color: c.muted }]}>{u.text}</Text>
        </View>
      ))}
    </View>
  );
}
