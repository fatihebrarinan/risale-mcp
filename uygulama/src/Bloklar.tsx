/** Cevabın blokları. Tanınmayan blok `text` ile gösterilir (sözleşmenin uyum kuralı). */
import * as Clipboard from 'expo-clipboard';
import { memo, useState, type ReactNode } from 'react';
import { AccessibilityInfo, Platform, Pressable, Text, ToastAndroid, View, type TextStyle } from 'react-native';
import type { Answer, Block, Source, Span } from './api-v1';
import { Kivrim } from './Kivrim';
import { M } from './metin';
import { Icon } from './Parca';
import { FONT, useTheme } from './tema';

type OpenSource = (id: string) => void;
type Quote = Extract<Block, { type: 'quote' }>;
type Places = Extract<Block, { type: 'places' }>;
type Script = 'quran' | 'arabic' | 'latin';

/** Yazıya göre yazı tipi, boy ve satır. Arapça satır aralığı harekeler kesilmesin diye geniştir. */
export function useScript() {
  const { c, scale, arScale } = useTheme();
  // `spans` verilirse: Türkçe cümlenin içinde Arapça varsa satır açılır, yoksa harekeler üst satıra değer
  return (script: Script, size = 17, spans?: Span[]): TextStyle => {
    const s = size * scale;
    const mixed = spans?.some((x) => 't' in x && x.ar);
    if (script === 'latin') return { fontFamily: FONT.metin, fontSize: s, lineHeight: s * (mixed ? 2 * Math.max(1, arScale) : 1.6), color: c.text };
    const big = size * arScale * (script === 'quran' ? 1.5 : 1.4);
    return { fontFamily: script === 'quran' ? FONT.kuran : FONT.arapca, fontSize: big, lineHeight: big * 1.9, color: c.text, textAlign: 'right' };
  };
}

// Arapçayla başlayan Türkçe satır ("“وليتذكر…” ile başlayan 2 parça") soldan sağa dizilsin
const ARABIC_FIRST = /^[^\p{L}]*\p{Script=Arabic}/u;

export function Ui({ children, size = 14, bold, color, style, lines }: { children: ReactNode; size?: number; bold?: boolean; color?: string; style?: TextStyle; lines?: number }) {
  const { c } = useTheme();
  return <Text numberOfLines={lines} style={[{ fontFamily: FONT.arayuz, fontWeight: bold ? '600' : '400', fontSize: size, lineHeight: size * 1.45, color: color ?? c.muted }, style]}>{typeof children === 'string' && ARABIC_FIRST.test(children) ? `\u200e${children}` : children}</Text>;
}

function RefMark({ n, id, open }: { n: number; id: string; open: OpenSource }) {
  const { c, scale } = useTheme();
  return (
    <Text onPress={() => open(id)} accessibilityRole="link" accessibilityLabel={`${M.kaynak} ${n}`}
      style={{ fontFamily: FONT.arayuz, fontWeight: '600', fontSize: 12.5 * scale, color: c.primary }}>{`\u00a0[${n}]`}</Text>
  );
}

export function Spans({ spans, open, size = 17 }: { spans: Span[]; open: OpenSource; size?: number }) {
  const { c, scale, arScale } = useTheme();
  return spans.map((s, i) => {
    if ('ref' in s) return <RefMark key={i} n={s.ref} id={s.id} open={open} />;
    return (
      <Text key={i} style={{
        ...(s.b && { fontWeight: '700' as const }), ...(s.i && { fontStyle: 'italic' as const }),
        ...(s.ar && { fontFamily: FONT.arapca, fontStyle: 'normal' as const, fontSize: size * scale * arScale * 1.25 }),
        ...((s.mark || s.code) && { backgroundColor: c.mark }),
      }}>{s.t}</Text>
    );
  });
}

function QuoteBlock({ b, sources, open }: { b: Quote; sources: Source[]; open: OpenSource }) {
  const { c } = useTheme();
  const script = useScript();
  const target = b.refs[0]?.id;
  const [copied, setCopied] = useState(false);
  const copy = async () => {
    const from = b.refs.map((r) => sources.find((s) => s.n === r.n)).filter((s) => !!s).map((s) => `${s.header} › ${s.label}`);
    const tr = b.translation && `${b.translation.label}: ${b.translation.text}`;
    await Clipboard.setStringAsync([b.text, tr, from.join('\n')].filter(Boolean).join('\n\n'));
    if (Platform.OS === 'android') { ToastAndroid.show(M.kopyalandi, ToastAndroid.SHORT); return; }
    AccessibilityInfo.announceForAccessibility(M.kopyalandi);            // iPhone'da sistemin kısa bildirimi yok
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  };
  // dokununca önce sayfa çevrilir, metin ondan sonra açılır (telefonda hareketler azaltılmışsa hemen açılır)
  const [size, setSize] = useState<{ width: number; height: number }>();
  const [going, setGoing] = useState<string>();
  const go = (id: string) => {
    if (going) return;
    AccessibilityInfo.isReduceMotionEnabled().then((still) => { if (still || !size) open(id); else setGoing(id); }, () => open(id));
  };
  const bad = b.verified === false;
  const inline = b.spans.some((s) => 'ref' in s);
  return (
    <View style={{ marginVertical: 10, zIndex: going ? 1 : 0 }} onLayout={(ev) => setSize(ev.nativeEvent.layout)}>
    <Pressable onPress={target ? () => go(target) : undefined} onLongPress={copy}
      android_ripple={{ color: c.soft }}
      style={{ paddingVertical: 11, paddingHorizontal: 15, backgroundColor: c.card, borderWidth: 1, borderColor: bad ? c.bad : c.line, borderRadius: 12, overflow: 'hidden' }}>
      <Ui size={12} color={bad ? c.bad : undefined}>
        {[b.layer && M.katman[b.layer], b.layer === 'kuran' && b.script === 'latin' && M.meali, b.publisher_translation && M.nasirMeali, bad && M.dogrulanamadi].filter(Boolean).join(' · ')}
      </Ui>
      <Text style={[script(b.script, 17, b.spans), { marginTop: 4 }]}>
        <Spans spans={b.spans} open={go} />
        {!inline && b.refs.map((r) => <RefMark key={r.n} n={r.n} id={r.id} open={go} />)}
      </Text>
      {b.translation && (
        <View style={{ marginTop: 10, paddingTop: 10, borderTopWidth: 1, borderColor: c.line }}>
          <Ui size={12}>{[b.translation.ref, b.translation.label].filter(Boolean).join(' · ')}</Ui>
          <Text style={[script('latin', 16, b.translation.spans), { marginTop: 2 }]}>
            {b.translation.spans ? <Spans spans={b.translation.spans} open={go} size={16} /> : b.translation.text}
          </Text>
        </View>
      )}
      {copied && <Ui size={12.5} bold color={c.primary} style={{ marginTop: 8 }}>{M.kopyalandi}</Ui>}
    </Pressable>
    {!!target && size && <Kivrim w={size.width} h={size.height} turning={!!going} done={() => { setGoing(undefined); if (going) open(going); }} />}
    </View>
  );
}

function Fold({ title, children }: { title: string; children: ReactNode }) {
  const { c } = useTheme();
  const [shown, setShown] = useState(false);
  return (
    <View style={{ marginVertical: 4 }}>
      <Pressable onPress={() => setShown(!shown)} accessibilityRole="button" accessibilityState={{ expanded: shown }} style={{ minHeight: 44, flexDirection: 'row', alignItems: 'center', gap: 8 }}>
        <Icon name={shown ? 'asagi' : 'ileri'} size={14} color={c.muted} /><Ui size={14.5} style={{ flex: 1 }}>{title}</Ui>
      </Pressable>
      {shown && <View style={{ paddingLeft: 22, paddingBottom: 8 }}>{children}</View>}
    </View>
  );
}

function PlaceList({ list, open }: { list: Places['lists'][number]; open: OpenSource }) {
  const { c } = useTheme();
  const [count, setCount] = useState(10);
  const left = list.rows.length - count;
  return (
    <View style={{ marginTop: 10 }}>
      <Ui bold color={c.text}>{list.title}</Ui>
      {!!list.summary && <Ui size={13}>{list.summary}</Ui>}
      {list.rows.slice(0, count).map((r, i) => (
        <Pressable key={i} onPress={() => r.ids[0] && open(r.ids[0])} style={{ paddingVertical: 7 }}>
          <Ui size={15} color={c.primary}>{r.ref}</Ui>
          {r.why.length > 0 && <Ui size={12.5}>{r.why.join(' · ')}</Ui>}
        </Pressable>
      ))}
      {left > 0 && (
        <Pressable onPress={() => setCount(count + 10)} style={{ paddingVertical: 10 }}>
          <Ui bold color={c.primary}>{M.yerDaha(Math.min(10, left))}</Ui>
        </Pressable>
      )}
    </View>
  );
}

export const BlockView = memo(function BlockView({ b, sources, open }: { b: Block; sources: Source[]; open: OpenSource }) {
  const { c, scale } = useTheme();
  const script = useScript();
  const text = script('latin');
  switch (b.type) {
    case 'paragraph':
      return <Text selectable style={[script('latin', 17, b.spans), { marginVertical: 6 }]}><Spans spans={b.spans} open={open} /></Text>;
    case 'heading':
      return (
        <Text accessibilityRole="header" style={{ fontFamily: FONT.arayuz, fontWeight: '600', fontSize: 17 * scale, lineHeight: 24 * scale, color: c.text, marginTop: 16, marginBottom: 4 }}>
          <Spans spans={b.spans} open={open} />
        </Text>
      );
    case 'list':
      return (
        <View style={{ marginVertical: 4 }}>
          {b.items.map((x, i) => (
            <View key={i} style={{ flexDirection: 'row', marginVertical: 3 }}>
              <Text style={[text, { width: (b.ordered ? 26 : 18) * scale, color: c.muted }]}>{b.ordered ? `${i + 1}.` : '•'}</Text>
              <Text selectable style={[script('latin', 17, x.spans), { flex: 1 }]}><Spans spans={x.spans} open={open} /></Text>
            </View>
          ))}
        </View>
      );
    case 'quote': return <QuoteBlock b={b} sources={sources} open={open} />;
    case 'fold': return <Fold title={b.title}>{b.blocks.map((x, i) => <BlockView key={i} b={x} sources={sources} open={open} />)}</Fold>;
    case 'places':
      return (
        <Fold title={b.title}>
          {!!b.note && <Ui size={13}>{b.note}</Ui>}
          {b.lists.map((l, i) => <PlaceList key={i} list={l} open={open} />)}
        </Fold>
      );
    case 'divider': return <View style={{ height: 1, backgroundColor: c.line, marginVertical: 14 }} />;
    default: return <Text selectable style={text}>{(b as { text?: string }).text ?? ''}</Text>;
  }
});

export function Sources({ answer, open }: { answer: Answer; open: OpenSource }) {
  const { c } = useTheme();
  if (!answer.sources.length) return null;
  const groups = new Map<string, Source[]>();
  for (const s of answer.sources) groups.set(s.header, [...(groups.get(s.header) ?? []), s]);
  const names = [...new Set(answer.sources.map((s) => s.source_name).filter(Boolean))];
  return (
    <View style={{ marginTop: 18, paddingTop: 12, borderTopWidth: 1, borderColor: c.line }}>
      <Ui size={16} bold color={c.text}>{M.kaynaklar}</Ui>
      {[...groups].map(([header, items]) => (
        <View key={header} style={{ marginTop: 10 }}>
          <Ui size={13} bold>{header}</Ui>
          {items.map((s) => (
            <Pressable key={s.n} onPress={() => open(s.id)} android_ripple={{ color: c.soft }} accessibilityRole="button"
              style={{ flexDirection: 'row', minHeight: 44, alignItems: 'flex-start', paddingVertical: 11, gap: 8 }}>
              <Ui bold color={c.primary}>{`[${s.n}]`}</Ui>
              <Ui size={15} color={s.verified ? c.text : c.bad} style={{ flex: 1 }}>{s.label + (s.verified ? '' : ` · ${M.dogrulanamadi}`)}</Ui>
            </Pressable>
          ))}
        </View>
      ))}
      {names.length > 0 && <Ui size={12.5} style={{ marginTop: 10 }}>{`${M.kaynak}: ${names.join(', ')}`}</Ui>}
      {!!answer.credit && <Ui size={12.5}>{answer.credit}</Ui>}
    </View>
  );
}
