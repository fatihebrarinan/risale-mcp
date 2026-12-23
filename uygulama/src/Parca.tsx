/** Ekranların ortak parçaları: simge, düğme, yazı kutusu, tam ekran sayfa. */
import { useEffect, useState, type ReactNode } from 'react';
import { ActivityIndicator, KeyboardAvoidingView, Modal, Pressable, ScrollView, TextInput, View, type TextInputProps, type ViewStyle } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import Svg, { Path } from 'react-native-svg';
import { Ui } from './Bloklar';
import { M } from './metin';
import { FONT, useTheme } from './tema';

const ICONS = {
  gecmis: 'M4 6h16M4 12h16M4 18h10',
  yeni: 'M12 5v14M5 12h14',
  ayar: 'M4 7h9M17 7h3M4 17h3M11 17h9M15 4.5v5M9 14.5v5',
  paylas: 'M12 3v12M7.5 7.5 12 3l4.5 4.5M5 12v7a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-7',
  bildir: 'M5 21V4M5 4h11l-2 4 2 4H5',
  geri: 'M15 5l-7 7 7 7',
  duzenle: 'M4 20h4L19 9l-4-4L4 16v4z',
  sil: 'M5 7h14M10 7V4h4v3M7 7l1 13h8l1-13',
};
export function Icon({ name, size = 24, color }: { name: keyof typeof ICONS; size?: number; color: string }) {
  return <Svg width={size} height={size} viewBox="0 0 24 24"><Path d={ICONS[name]} stroke={color} strokeWidth={1.8} fill="none" strokeLinecap="round" strokeLinejoin="round" /></Svg>;
}
export function IconButton({ name, label, press, color, size }: { name: keyof typeof ICONS; label: string; press: () => void; color?: string; size?: number }) {
  const { c } = useTheme();
  return (
    <Pressable onPress={press} accessibilityRole="button" accessibilityLabel={label} android_ripple={{ color: c.soft, borderless: true, radius: 22 }}
      style={{ width: 48, height: 48, alignItems: 'center', justifyContent: 'center' }}><Icon name={name} size={size} color={color ?? c.primary} /></Pressable>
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

export function Field({ label, ...props }: { label: string } & TextInputProps) {
  const { c } = useTheme();
  return (
    <View style={{ marginTop: 14 }}>
      <Ui bold color={c.text}>{label}</Ui>
      <TextInput accessibilityLabel={label} placeholderTextColor={c.muted} cursorColor={c.primary} selectionColor={c.primary} {...props}
        style={{ marginTop: 6, minHeight: 48, borderRadius: 12, borderWidth: 1, borderColor: c.line, backgroundColor: c.card, paddingHorizontal: 14, paddingVertical: 11, color: c.text, fontFamily: FONT.arayuz, fontSize: 16, textAlignVertical: props.multiline ? 'top' : 'center' }} />
    </View>
  );
}

export const Fault = ({ text }: { text: string }) => {
  const { c } = useTheme();
  return text ? <View accessibilityLiveRegion="polite" style={{ marginTop: 14, padding: 12, borderRadius: 12, backgroundColor: c.badBg }}><Ui size={14.5} color={c.bad}>{text}</Ui></View> : null;
};

export const Title = ({ children }: { children: string }) => {
  const { c } = useTheme();
  return <View accessibilityRole="header" style={{ marginTop: 26, marginBottom: 4 }}><Ui size={16} bold color={c.text}>{children}</Ui></View>;
};

type Choice = { text: string; press?: () => void; danger?: boolean };
type Question = { title: string; note?: string; choices: Choice[] };
let show: (q: Question | null) => void = () => {};
/** Uygulamanın kendi penceresi; seçenek verilmezse yalnız "Tamam". Geri düğmesi vazgeçer. */
export const ask = (title: string, note?: string, choices: Choice[] = [{ text: M.tamam }]) => show({ title, note, choices });

/** Uygulamada bir tane, kökte durur. */
export function DialogHost() {
  const { c } = useTheme();
  const [q, setQ] = useState<Question | null>(null);
  useEffect(() => { show = setQ; return () => { show = () => {}; }; }, []);
  const close = () => setQ(null);
  return (
    <Modal visible={!!q} transparent animationType="fade" onRequestClose={close} statusBarTranslucent navigationBarTranslucent>
      <View style={{ flex: 1, justifyContent: 'center', padding: 24, backgroundColor: '#0007' }}>
        <View accessibilityViewIsModal style={{ maxHeight: '86%', borderRadius: 18, backgroundColor: c.bg, padding: 20 }}>
          <ScrollView style={{ flexGrow: 0 }}>
            <View accessibilityRole="header"><Ui size={17} bold color={c.text}>{q?.title ?? ''}</Ui></View>
            {!!q?.note && <Ui size={14.5} style={{ marginTop: 8 }}>{q.note}</Ui>}
          </ScrollView>
          <View style={{ gap: 8, marginTop: 18 }}>
            {q?.choices.map((x) => <Button key={x.text} label={x.text} kind={x.danger ? 'tehlike' : x.press || q.choices.length === 1 ? 'dolu' : 'sade'} press={() => { close(); x.press?.(); }} />)}
          </View>
        </View>
      </View>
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
        <View style={{ paddingTop: inset.top, flexDirection: 'row', alignItems: 'center', borderBottomWidth: 1, borderColor: c.line }}>
          <IconButton name="geri" label={M.geri} press={close} />
          <View accessibilityRole="header"><Ui size={18} bold color={c.text}>{title}</Ui></View>
        </View>
        <ScrollView keyboardShouldPersistTaps="handled" contentContainerStyle={{ padding: 16, paddingBottom: inset.bottom + 32 }}>{children}</ScrollView>
      </KeyboardAvoidingView>
    </Modal>
  );
}
