/** Sol panel, sitedeki gibi: yeni konuşma, geçmiş (güne göre), altta hesap ve ayarlar. */
import { useEffect, useState } from 'react';
import { ActivityIndicator, Image, Pressable, ScrollView, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { deleteConversation, getConversations, renameConversation, type Listed } from './api';
import { Ui } from './Bloklar';
import { M } from './metin';
import { ask, askText, Button, Fault, Icon, IconButton } from './Parca';
import { FONT, useTheme } from './tema';
import { localTurns, saveLocalTurns } from './yerel';

type Props = {
  open: boolean; email: string | null; keeps: boolean; current: string | null; localOpen: boolean; close: () => void; fresh: () => void; pick: (id: string) => void; pickLocal: () => void;
  removed: (id: string | null) => void; renamed: (id: string, title: string) => void; settings: () => void; signIn: (register: boolean) => void;
};

export const LOGO = { light: require('../assets/splash-icon.png'), dark: require('../assets/splash-icon-koyu.png') };

/** Sitenin öbekleri: bugün, dün, önceki 7 gün, önceki 30 gün, daha eski. */
function groupOf(ts: number): string {
  const start = new Date();
  start.setHours(0, 0, 0, 0);
  const days = Math.max(0, Math.ceil((start.getTime() / 1000 - ts) / 86400));
  return M.gunler.find(([, limit]) => days <= limit)![0];
}

// panel kapanınca bileşen kalkar: liste bir sonraki açılışta hemen görünsün, arkada yenilensin
let kept: { email: string; rows: Listed[] } | null = null;

export function SidePanel(p: Props) {
  const { c, dark } = useTheme();
  const inset = useSafeAreaInsets();
  const [rows, setRows] = useState<Listed[] | null>(() => (kept && kept.email === p.email ? kept.rows : null));
  const [local, setLocal] = useState(localTurns);
  const [error, setError] = useState('');
  const load = () => { setError(''); getConversations().then(setRows, (e) => setError(e.message)); };
  useEffect(() => { if (rows && p.email) kept = { email: p.email, rows }; }, [rows]);
  useEffect(() => { if (p.open) { setLocal(localTurns()); if (p.email) load(); } }, [p.open, p.email]);

  const attempt = (work: Promise<unknown>, then: () => void) => { work.then(then, (e) => setError(e.message)); };
  const remove = (r: Listed) => ask(M.konusmaSilinsin, r.title, [
    { text: M.sil, danger: true, press: () => attempt(deleteConversation({ id: r.id }), () => { setRows((all) => all?.filter((x) => x.id !== r.id) ?? null); p.removed(r.id); }) },
    { text: M.vazgec },
  ]);
  const rename = (r: Listed) => askText(M.konusmaAdi, r.title, 120, (title) =>
    attempt(renameConversation(r.id, title), () => { setRows((all) => all?.map((x) => (x.id === r.id ? { ...x, title } : x)) ?? null); p.renamed(r.id, title); }));
  const menu = (r: Listed) => ask(r.title, undefined, [
    { text: M.adDegistir, plain: true, press: () => rename(r) },
    { text: M.sil, danger: true, press: () => remove(r) },
    { text: M.vazgec },
  ]);
  const removeLocal = () => ask(M.konusmaSilinsin, local[0].question, [
    { text: M.sil, danger: true, press: () => { saveLocalTurns([]); setLocal([]); p.removed(null); } },
    { text: M.vazgec },
  ]);
  const heading = (text: string) => <View key={text} accessibilityRole="header" style={{ marginTop: 16, marginBottom: 4, marginHorizontal: 12 }}><Ui size={12} bold>{text}</Ui></View>;
  const row = (key: string, title: string, on: boolean, press: () => void, more: () => void) => (
    <View key={key} style={{ flexDirection: 'row', alignItems: 'center', borderRadius: 9, backgroundColor: on ? c.mark : 'transparent', overflow: 'hidden' }}>
      <Pressable onPress={press} onLongPress={more} android_ripple={{ color: c.line }} accessibilityRole="button" accessibilityState={{ selected: on }} style={{ flex: 1, minHeight: 44, paddingLeft: 12, justifyContent: 'center' }}>
        <Ui size={15} bold={on} color={c.text} lines={1}>{title}</Ui>
      </Pressable>
      <IconButton name="daha" size={18} small color={c.muted} label={M.islemler(title)} press={more} />
    </View>
  );

  let last = '';
  return (
    <View style={{ flex: 1, paddingTop: inset.top, paddingBottom: inset.bottom }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', paddingLeft: 14, paddingRight: 4, minHeight: 52 }}>
        <Image source={dark ? LOGO.dark : LOGO.light} style={{ width: 26, height: 26, marginRight: 8 }} accessible={false} />
        <Text maxFontSizeMultiplier={1.4} numberOfLines={1} style={{ flex: 1, fontFamily: FONT.ad, fontSize: 20, color: c.text }}>{M.ad}</Text>
        <IconButton name="panel" size={22} color={c.muted} label={M.paneliKapat} press={p.close} />
      </View>
      <Pressable onPress={p.fresh} accessibilityRole="button" android_ripple={{ color: c.soft }}
        style={{ marginHorizontal: 10, marginTop: 4, marginBottom: 8, minHeight: 46, flexDirection: 'row', alignItems: 'center', gap: 10, paddingHorizontal: 14, borderRadius: 12, borderWidth: 1, borderColor: c.line, backgroundColor: c.card, overflow: 'hidden', boxShadow: '0px 1px 2px rgba(0,0,0,0.04)' }}>
        <Icon name="yaz" size={19} color={c.text} /><Ui size={15.5} bold color={c.text}>{M.yeni}</Ui>
      </Pressable>
      <ScrollView style={{ flex: 1 }} contentContainerStyle={{ paddingHorizontal: 6, paddingBottom: 12 }}>
        {local.length > 0 && <>{heading(M.telefonda)}{row('local', local[0].question, p.localOpen, p.pickLocal, removeLocal)}</>}
        {!!error && <View style={{ margin: 8 }}><Fault text={error} /><Button label={M.yeniden} press={load} kind="sade" style={{ marginTop: 8 }} /></View>}
        {!!p.email && !rows && !error && <ActivityIndicator color={c.primary} style={{ margin: 24 }} />}
        {!!p.email && !p.keeps && <Ui size={13} style={{ margin: 12 }}>{M.saklamaKapali}</Ui>}
        {!!p.email && p.keeps && rows?.length === 0 && <Ui size={13} style={{ margin: 12 }}>{M.gecmisBos}</Ui>}
        {!!p.email && rows?.flatMap((r) => {
          const group = groupOf(r.updated), item = row(r.id, r.title, r.id === p.current, () => p.pick(r.id), () => menu(r));
          if (group === last) return [item];
          last = group;
          return [heading(group), item];
        })}
      </ScrollView>
      {!p.email && (
        <View style={{ margin: 10, padding: 14, borderRadius: 14, backgroundColor: c.mark }}>
          <Ui size={15} bold color={c.text}>{M.saklansin}</Ui>
          <Ui size={13.5} style={{ marginTop: 4, marginBottom: 10 }}>{M.saklansinNot}</Ui>
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', alignItems: 'center', columnGap: 14 }}>
            <Button label={M.hesapAc} press={() => p.signIn(true)} />
            <Pressable onPress={() => p.signIn(false)} accessibilityRole="button" style={{ minHeight: 48, justifyContent: 'center' }}><Ui size={15} bold color={c.primary} style={{ textDecorationLine: 'underline' }}>{M.giris}</Ui></Pressable>
          </View>
        </View>
      )}
      <Pressable onPress={p.settings} accessibilityRole="button" accessibilityLabel={M.ayarlar} android_ripple={{ color: c.line }}
        style={{ minHeight: 56, flexDirection: 'row', alignItems: 'center', gap: 10, paddingHorizontal: 16, borderTopWidth: 1, borderColor: c.line }}>
        {!!p.email && <View style={{ width: 30, height: 30, borderRadius: 15, alignItems: 'center', justifyContent: 'center', backgroundColor: c.primary }}><Ui size={14} bold color={c.onPrimary}>{p.email[0].toLocaleUpperCase(M.dil)}</Ui></View>}
        <Ui size={15} color={c.text} lines={1} style={{ flex: 1 }}>{p.email ?? M.ayarlar}</Ui>
        <Icon name="disli" size={22} color={c.muted} />
      </Pressable>
    </View>
  );
}
