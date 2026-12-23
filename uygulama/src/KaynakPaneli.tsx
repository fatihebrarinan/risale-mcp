/** Sağdan açılan Kaynaklar, sitedeki gibi: bölüm başlığı altında her kaynak bir kart. Birden çok cevap varsa sorusuyla. */
import { Pressable, SectionList, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import type { Answer, Source } from './api-v1';
import { Ui } from './Bloklar';
import { M } from './metin';
import { IconButton } from './Parca';
import { useTheme } from './tema';

export type Answered = { key: string; question: string; answer: Answer };

export function SourcePanel({ answers, open, close }: { answers: Answered[]; open: (id: string) => void; close: () => void }) {
  const { c } = useTheme();
  const inset = useSafeAreaInsets();
  const sections = answers.flatMap(({ key, question, answer }) => {
    const groups = new Map<string, Source[]>();
    for (const s of answer.sources) groups.set(s.header, [...(groups.get(s.header) ?? []), s]);
    return [...groups].map(([header, data], i) => ({ key: key + header, header, question: i === 0 && answers.length > 1 ? question : '', data }));
  });
  return (
    <View style={{ flex: 1, paddingTop: inset.top }}>
      <View style={{ minHeight: 52, flexDirection: 'row', alignItems: 'center', paddingLeft: 16, paddingRight: 4, borderBottomWidth: 1, borderColor: c.line }}>
        <View accessibilityRole="header" style={{ flex: 1 }}><Ui size={16} bold color={c.text}>{M.kaynaklar}</Ui></View>
        <IconButton name="kapat" size={20} color={c.muted} label={M.kapat} press={close} />
      </View>
      <SectionList sections={sections} keyExtractor={(s, i) => `${s.n}-${i}`} stickySectionHeadersEnabled initialNumToRender={20} contentContainerStyle={{ paddingBottom: inset.bottom + 20 }}
        renderSectionHeader={({ section }) => (
          <View style={{ backgroundColor: c.card, paddingHorizontal: 16, paddingTop: 14, paddingBottom: 7, borderBottomWidth: 1, borderColor: c.line }}>
            {!!section.question && <Ui size={14.5} bold color={c.primary} style={{ marginBottom: 6 }}>{section.question}</Ui>}
            <Ui size={13} bold>{section.header}</Ui>
          </View>
        )}
        renderItem={({ item: s }) => (
          <Pressable onPress={() => open(s.id)} accessibilityRole="button" android_ripple={{ color: c.soft }}
            style={{ marginHorizontal: 14, marginTop: 8, flexDirection: 'row', gap: 10, padding: 12, borderRadius: 12, borderWidth: 1, borderColor: c.line, backgroundColor: c.bg, overflow: 'hidden' }}>
            <View style={{ minWidth: 27, height: 21, marginTop: 1, paddingHorizontal: 5, borderRadius: 7, alignItems: 'center', justifyContent: 'center', backgroundColor: s.verified ? c.primary : c.bad }}>
              <Ui size={12} bold color={c.onPrimary}>{String(s.n)}</Ui>
            </View>
            <View style={{ flex: 1 }}>
              <Ui size={14.5} bold color={c.text}>{s.label}</Ui>
              {!s.verified && <Ui size={12.5} color={c.bad}>{M.dogrulanamadi}</Ui>}
              {!!s.source_name && <Ui size={12.5} style={{ marginTop: 2 }}>{`${M.kaynak}: ${s.source_name}`}</Ui>}
            </View>
          </Pressable>
        )} />
    </View>
  );
}
