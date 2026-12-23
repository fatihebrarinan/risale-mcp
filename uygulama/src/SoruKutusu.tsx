/** Tek parça soru kutusu (sitede S28.8): üstte yazı alanı, altta cevabın uzunluğu ve yuvarlak gönder düğmesi. */
import { useState } from 'react';
import { ActivityIndicator, Pressable, TextInput, View } from 'react-native';
import { Ui } from './Bloklar';
import { M } from './metin';
import { Icon, Segment } from './Parca';
import { FONT, useTheme } from './tema';

type Props = { text: string; setText: (t: string) => void; hint: string; busy: boolean; send: () => void; detailed: boolean; setDetailed: (d: boolean) => void; maxLength: number };

export function Composer({ text, setText, hint, busy, send, detailed, setDetailed, maxLength }: Props) {
  const { c } = useTheme();
  const [focused, setFocused] = useState(false);
  const off = busy || !text.trim();
  return (
    <View style={{ borderRadius: 24, borderWidth: 1, borderColor: focused ? c.primary : c.line, backgroundColor: c.card, paddingTop: 6, paddingBottom: 8, paddingLeft: 16, paddingRight: 9, boxShadow: '0px 8px 24px -10px rgba(0,0,0,0.25)' }}>
      <TextInput value={text} onChangeText={setText} multiline maxLength={maxLength} placeholder={hint} placeholderTextColor={c.muted} cursorColor={c.primary} selectionColor={c.primary} accessibilityLabel={hint}
        onFocus={() => setFocused(true)} onBlur={() => setFocused(false)}
        style={{ minHeight: 42, maxHeight: 150, paddingHorizontal: 0, paddingVertical: 8, color: c.text, fontFamily: FONT.arayuz, fontSize: 16.5, textAlignVertical: 'top' }} />
      <View style={{ flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between' }}>
        <Segment options={[[false, M.ozlu], [true, M.ayrintili]]} value={detailed} pick={setDetailed} label={M.uzunluk} />
        <Pressable onPress={send} disabled={off} accessibilityRole="button" accessibilityLabel={M.sor} accessibilityState={{ disabled: off, busy }}
          style={{ width: 44, height: 44, borderRadius: 22, alignItems: 'center', justifyContent: 'center', backgroundColor: c.primary, opacity: off && !busy ? 0.4 : 1 }}>
          {busy ? <ActivityIndicator color={c.onPrimary} /> : <Icon name="gonder" size={22} color={c.onPrimary} />}
        </Pressable>
      </View>
    </View>
  );
}
