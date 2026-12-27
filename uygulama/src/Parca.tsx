/** Ekranların ortak parçaları: simge, düğme, yazı kutusu, tam ekran sayfa. */
import { useEffect, useState, type ReactNode } from 'react';
import { ActivityIndicator, Alert, KeyboardAvoidingView, Modal, Platform, Pressable, ScrollView, TextInput, View, type TextInputProps, type ViewStyle } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import Svg, { Path } from 'react-native-svg';
import { Ui } from './Bloklar';
import { M } from './metin';
import { FONT, useTheme } from './tema';

// sitenin simgeleri (20 birimlik), çizgi kalınlığı aynı
const ICONS = {
  panel: 'M4.5 3.5h11a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2h-11a2 2 0 0 1-2-2v-9a2 2 0 0 1 2-2zM7.5 3.5v13',
  yaz: 'M9.5 3.7H5.2a2 2 0 0 0-2 2v9.1a2 2 0 0 0 2 2h9.1a2 2 0 0 0 2-2v-4.3M15.1 2.9l2 2-7.2 7.2-2.7.7.7-2.7z',
  gonder: 'M10 16V4M5 9l5-5 5 5',
  kapat: 'M5 5l10 10M15 5L5 15',
  daha: 'M4.5 10h.01M10 10h.01M15.5 10h.01',
  yenile: 'M16 10a6 6 0 1 1-1.8-4.3M16 3.5v3.2h-3.2',
  disli: 'M10 7.4a2.6 2.6 0 1 0 0 5.2a2.6 2.6 0 0 0 0-5.2zM10 2.5v2.2M10 15.3v2.2M2.5 10h2.2M15.3 10h2.2M4.7 4.7l1.6 1.6M13.7 13.7l1.6 1.6M4.7 15.3l1.6-1.6M13.7 6.3l1.6-1.6',
  paylas: 'M10 2.5v10M6.3 6.2 10 2.5l3.7 3.7M4.2 10v5.8a1.7 1.7 0 0 0 1.7 1.7h8.2a1.7 1.7 0 0 0 1.7-1.7V10',
  bildir: 'M4.5 17.5V3.3M4.5 3.3h9.2l-1.7 3.4 1.7 3.3H4.5',
  geri: 'M12.5 4.2 6.7 10l5.8 5.8',
  ileri: 'M7.5 4.2l5.8 5.8-5.8 5.8',
  asagi: 'M4.2 7.5l5.8 5.8 5.8-5.8',
  sil: 'M4 6h12M8 6V4h4v2M6 6l1 10h6l1-10',
};
export type IconName = keyof typeof ICONS;
export function Icon({ name, size = 22, color }: { name: IconName; size?: number; color: string }) {
  return <Svg width={size} height={size} viewBox="0 0 20 20"><Path d={ICONS[name]} stroke={color} strokeWidth={name === 'daha' ? 2.4 : name === 'gonder' ? 2 : 1.5} fill="none" strokeLinecap="round" strokeLinejoin="round" /></Svg>;
}
export function IconButton({ name, label, press, color, size, small }: { name: IconName; label: string; press: () => void; color?: string; size?: number; small?: boolean }) {
  const { c } = useTheme();
  return (
    <Pressable onPress={press} accessibilityRole="button" accessibilityLabel={label} android_ripple={{ color: c.line, borderless: true, radius: 21 }}
      style={{ width: small ? 42 : 48, height: small ? 44 : 48, alignItems: 'center', justifyContent: 'center' }}><Icon name={name} size={size} color={color ?? c.text} /></Pressable>
  );
}

/** Yan yana seçenekler, seçili olan kabarık (sitede Özlü · Ayrıntılı). */
export function Segment<T extends string | boolean>({ options, value, pick, label, wide }: { options: [T, string][]; value: T; pick: (v: T) => void; label: string; wide?: boolean }) {
  const { c, dark } = useTheme();
  return (
    <View accessibilityRole="radiogroup" accessibilityLabel={label} style={{ flexDirection: 'row', padding: 3, gap: 2, borderRadius: 999, backgroundColor: c.soft }}>
      {options.map(([v, text]) => {
        const on = v === value;
        return (
          <Pressable key={String(v)} onPress={() => pick(v)} accessibilityRole="radio" accessibilityState={{ checked: on }} hitSlop={{ top: 6, bottom: 6 }}
            style={{ flex: wide ? 1 : undefined, minHeight: 34, paddingHorizontal: 13, alignItems: 'center', justifyContent: 'center', borderRadius: 999, backgroundColor: on ? (dark ? c.line : c.card) : 'transparent', boxShadow: on ? '0px 1px 2px rgba(0,0,0,0.12)' : undefined }}>
            <Ui size={13.5} bold={on} color={on ? c.text : c.muted}>{text}</Ui>
          </Pressable>
        );
      })}
    </View>
  );
}

export function Button({ label, press, busy, off, kind = 'dolu', style }: { label: string; press: () => void; busy?: boolean; off?: boolean; kind?: 'dolu' | 'sade' | 'tehlike'; style?: ViewStyle }) {
  const { c } = useTheme();
  const full = kind === 'dolu', color = full ? c.onPrimary : kind === 'tehlike' ? c.bad : c.primary;
  return (
    <Pressable onPress={press} disabled={busy || off} accessibilityRole="button" accessibilityState={{ disabled: busy || off, busy }} android_ripple={{ color: c.soft }}
      style={[{ minHeight: 48, paddingHorizontal: 16, paddingVertical: 11, borderRadius: 12, alignItems: 'center', justifyContent: 'center', borderWidth: 1,
        borderColor: full ? c.primary : c.line, backgroundColor: full ? c.primary : 'transparent', opacity: busy || off ? 0.5 : 1 }, style]}>
      {busy ? <ActivityIndicator color={color} /> : <Ui size={15.5} bold color={color}>{label}</Ui>}
    </Pressable>
  );
}

export function Field({ label, name, ...props }: { label: string; name?: string } & TextInputProps) {
  const { c } = useTheme();
  return (
    <View style={{ marginTop: 14 }}>
      {!!label && <Ui bold color={c.text}>{label}</Ui>}
      <TextInput accessibilityLabel={name ?? label} placeholderTextColor={c.muted} cursorColor={c.primary} selectionColor={c.primary} {...props}
        style={{ marginTop: 6, minHeight: 48, borderRadius: 12, borderWidth: 1, borderColor: c.line, backgroundColor: c.card, paddingHorizontal: 14, paddingVertical: 11, color: c.text, fontFamily: FONT.arayuz, fontSize: 16, textAlignVertical: props.multiline ? 'top' : 'center' }} />
    </View>
  );
}

export const Fault = ({ text }: { text: string }) => {
  const { c } = useTheme();
  return text ? <View accessibilityLiveRegion="polite" style={{ marginTop: 14, padding: 12, borderRadius: 12, backgroundColor: c.badBg }}><Ui size={14.5} color={c.bad}>{text}</Ui></View> : null;
};


type Choice = { text: string; press?: () => void; danger?: boolean; plain?: boolean };
type Question = { title: string; note?: string; choices: Choice[]; field?: { most: number; save: (text: string) => void } };
let show: (q: Question | null) => void = () => {};
const IPHONE = Platform.OS === 'ios';
/** Uygulamanın kendi penceresi; seçenek verilmezse yalnız "Tamam". Geri düğmesi vazgeçer. iPhone açık bir sayfanın üstüne
 *  ikinci pencere açmaz (Ayarlar'da "silinsin mi?" görünmezdi), orada sistemin kendi penceresi kullanılır. */
export const ask = (title: string, note?: string, choices: Choice[] = [{ text: M.tamam }]) => (IPHONE
  ? Alert.alert(title, note, choices.map((x) => ({ text: x.text, onPress: x.press, style: x.danger ? 'destructive' : x.press || choices.length === 1 ? 'default' : 'cancel' })))
  : show({ title, note, choices }));
/** Tek satırlık yazı isteyen pencere. */
export const askText = (title: string, value: string, most: number, save: (text: string) => void) => {
  if (IPHONE) {
    Alert.prompt(title, undefined, [{ text: M.vazgec, style: 'cancel' }, { text: M.kaydet, onPress: (t?: string) => { const got = (t ?? '').trim().slice(0, most); if (got) save(got); } }], 'plain-text', value);
    return;
  }
  start = value; show({ title, choices: [], field: { most, save } });
};
let start = '';

/** Uygulamada bir tane, kökte durur. */
export function DialogHost() {
  const { c } = useTheme();
  const [q, setQ] = useState<Question | null>(null);
  const [text, setText] = useState('');
  useEffect(() => { if (q?.field) setText(start); }, [q]);
  useEffect(() => { show = setQ; return () => { show = () => {}; }; }, []);
  const close = () => setQ(null);
  const save = () => { const t = text.trim(); if (t && q?.field) { q.field.save(t); close(); } };
  return (
    <Modal visible={!!q} transparent animationType="fade" onRequestClose={close} statusBarTranslucent navigationBarTranslucent>
      <KeyboardAvoidingView behavior="padding" style={{ flex: 1, justifyContent: 'center', padding: 24, backgroundColor: '#0007' }}>
        <View accessibilityViewIsModal style={{ maxHeight: '86%', borderRadius: 18, backgroundColor: c.bg, padding: 20 }}>
          <ScrollView style={{ flexGrow: 0 }}>
            <View accessibilityRole="header"><Ui size={17} bold color={c.text}>{q?.title ?? ''}</Ui></View>
            {!!q?.note && <Ui size={14.5} style={{ marginTop: 8 }}>{q.note}</Ui>}
          </ScrollView>
          {q?.field && (
            <View>
              <Field label="" name={q.title} value={text} onChangeText={setText} maxLength={q.field.most} autoFocus onSubmitEditing={save} />
              <View style={{ flexDirection: 'row', gap: 8, marginTop: 16 }}>
                <Button label={M.vazgec} press={close} kind="sade" style={{ flex: 1 }} />
                <Button label={M.kaydet} press={save} off={!text.trim()} style={{ flex: 1 }} />
              </View>
            </View>
          )}
          <View style={{ gap: 8, marginTop: q?.field ? 0 : 18 }}>
            {q?.choices.map((x) => <Button key={x.text} label={x.text} kind={x.danger ? 'tehlike' : (x.press && !x.plain) || q.choices.length === 1 ? 'dolu' : 'sade'} press={() => { close(); x.press?.(); }} />)}
          </View>
        </View>
      </KeyboardAvoidingView>
    </Modal>
  );
}

/** Tam ekran sayfa; telefonun geri düğmesi kapatır. */
export function Page({ title, open, close, children }: { title: string; open: boolean; close: () => void; children: ReactNode }) {
  const { c } = useTheme();
  const inset = useSafeAreaInsets();
  return (
    <Modal visible={open} animationType="slide" onRequestClose={close} statusBarTranslucent navigationBarTranslucent>
      <KeyboardAvoidingView behavior="padding" style={{ flex: 1, backgroundColor: c.bg }}>
        <View style={{ paddingTop: inset.top, flexDirection: 'row', alignItems: 'center', minHeight: 52, borderBottomWidth: 1, borderColor: c.line }}>
          <IconButton name="geri" label={M.geri} press={close} />
          <View accessibilityRole="header"><Ui size={17} bold color={c.text}>{title}</Ui></View>
        </View>
        <ScrollView keyboardShouldPersistTaps="handled" contentContainerStyle={{ padding: 16, paddingBottom: inset.bottom + 32 }}>{children}</ScrollView>
      </KeyboardAvoidingView>
    </Modal>
  );
}

/** Ayarların öbeği: başlık ve kart; satırları `Row`. */
export function Group({ title, children }: { title: string; children: ReactNode }) {
  const { c } = useTheme();
  return (
    <View style={{ marginBottom: 22 }}>
      <View accessibilityRole="header" style={{ marginLeft: 4, marginBottom: 7 }}><Ui size={13} bold>{title}</Ui></View>
      <View style={{ borderRadius: 16, borderWidth: 1, borderColor: c.line, backgroundColor: c.card, overflow: 'hidden' }}>{children}</View>
    </View>
  );
}
export function Row({ label, press, danger, first, icon = 'ileri', role = 'button' }: { label: string; press: () => void; danger?: boolean; first?: boolean; icon?: IconName; role?: 'button' | 'link' }) {
  const { c } = useTheme();
  return (
    <Pressable onPress={press} accessibilityRole={role} android_ripple={{ color: c.soft }} style={{ minHeight: 52, flexDirection: 'row', alignItems: 'center', gap: 10, paddingHorizontal: 16, paddingVertical: 8, borderTopWidth: first ? 0 : 1, borderColor: c.line }}>
      <Ui size={15.5} color={danger ? c.bad : c.text} style={{ flex: 1 }}>{label}</Ui>
      <Icon name={icon} size={16} color={danger ? c.bad : c.muted} />
    </Pressable>
  );
}
