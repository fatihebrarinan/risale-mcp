/** Cevabın altı: paylaşma, "Aradığınızı buldunuz mu?", bildirme (mağazaların yapay zekâ içeriği şartı). */
import { useState } from 'react';
import { Pressable, Share, Switch, View } from 'react-native';
import { sendFeedback, sendReport, share, type Given, type Vote, type Where } from './api';
import type { Turn } from './api-v1';
import { Ui } from './Bloklar';
import { M } from './metin';
import { ask, Button, Fault, Field, Icon, Page } from './Parca';
import { useTheme } from './tema';
import { localShares, saveLocalShares } from './yerel';

type Props = { last: boolean; where: Where; question: string; given: Given | null; earlier: Turn[] | null; index: number };

/** `earlier`: saklanmayan konuşmada bu cevaba kadarki turlar (kendisi dahil), saklanan konuşmada null. */
export function AnswerFoot({ last, where, question, given, earlier, index }: Props) {
  const { c } = useTheme();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [reporting, setReporting] = useState(false);

  const make = async (scope: 'answer' | 'conversation') => {
    setBusy(true); setError('');
    try {
      const made = await share({ scope, ...('turn' in where ? { turns: scope === 'answer' ? [where.turn] : earlier ?? [where.turn] } : where) });
      if (made.key) saveLocalShares([{ id: made.id, url: made.url, key: made.key, title: question }, ...localShares()]);
      await Share.share({ message: `${question.slice(0, 200)}\n${made.url}` });
    } catch (e) { setError(e instanceof Error ? e.message : M.baglanti); }
    setBusy(false);
  };
  const choose = () => ask(M.paylasilsin, M.paylasNot, [
    { text: M.buCevap, press: () => { make('answer'); } },
    ...(index > 0 ? [{ text: M.buraya(index + 1), press: () => { make('conversation'); } }] : []),
    { text: M.vazgec },
  ]);
  const action = (icon: 'paylas' | 'bildir', label: string, press: () => void) => (
    <Pressable onPress={press} disabled={busy} accessibilityRole="button" android_ripple={{ color: c.soft }} style={{ minHeight: 48, flexDirection: 'row', alignItems: 'center', gap: 8, opacity: busy ? 0.5 : 1 }}>
      <Icon name={icon} size={19} color={c.muted} /><Ui>{label}</Ui>
    </Pressable>
  );
  return (
    <View style={{ marginTop: 12 }}>
      {(last || given) && <Feedback where={where} given={given} />}
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', columnGap: 18 }}>
        {action('paylas', M.paylas, choose)}
        {action('bildir', M.bildir, () => setReporting(true))}
      </View>
      <Fault text={error} />
      <Page title={M.bildir} open={reporting} close={() => setReporting(false)}>{reporting && <Report where={where} done={() => setReporting(false)} />}</Page>
    </View>
  );
}

/** S32: seçim ve not sonradan da değişir. Sunucu satırı bütünüyle yazar: seçim değişirken kayıtlı not ve izin de gider. */
function Feedback({ where, given }: { where: Where; given: Given | null }) {
  const { c } = useTheme();
  const [saved, setSaved] = useState<Given | null>(given);
  const [vote, setVote] = useState<Vote | null>(given?.vote ?? null);
  const [note, setNote] = useState(given?.note ?? '');
  const [withText, setWithText] = useState(given?.shared ?? false);
  const [editing, setEditing] = useState(false);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const send = async (v: Vote, extra: boolean) => {
    setVote(v); setError(''); setBusy(true);
    const next = { note: extra ? note.trim() : saved?.note ?? '', shared: extra ? withText : saved?.shared ?? false };
    try {
      setSaved({ vote: v, id: await sendFeedback(where, v, saved?.id, next.note || undefined, next.shared), ...next });
      setEditing(!extra);
    } catch (e) { setVote(saved?.vote ?? null); setError(e instanceof Error ? e.message : M.baglanti); }
    setBusy(false);
  };
  const changed = note.trim() !== (saved?.note ?? '') || withText !== (saved?.shared ?? false);
  return (
    <View>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', alignItems: 'center', gap: 7, marginBottom: 6 }}>
        <Ui size={15.5} bold color={c.text} style={{ width: '100%' }}>{M.bulduMu}</Ui>
        {M.oylar.map(([v, label]) => (
          <Pressable key={v} onPress={() => { if (v !== vote) send(v, false); }} disabled={busy} accessibilityRole="radio" accessibilityState={{ checked: vote === v, disabled: busy }}
            hitSlop={{ top: 3, bottom: 3 }} style={{ minHeight: 40, paddingHorizontal: 18, justifyContent: 'center', borderRadius: 999, borderWidth: 1, borderColor: vote === v ? c.primary : c.line, backgroundColor: vote === v ? c.mark : c.card }}>
            <Ui size={15} bold={vote === v} color={c.text}>{label}</Ui>
          </Pressable>
        ))}
      </View>
      {editing && (
        <View style={{ paddingBottom: 10 }}>
          <Field label={M.tesekkur} value={note} onChangeText={setNote} multiline maxLength={1000} placeholder={M.notYazin} />
          <View style={{ flexDirection: 'row', alignItems: 'center', gap: 12, marginVertical: 10 }}>
            <Ui size={13} style={{ flex: 1 }}>{M.cevabiGonder}</Ui>
            <Switch value={withText} onValueChange={setWithText} accessibilityLabel={M.cevabiGonder} trackColor={{ true: c.primary, false: c.line }} thumbColor="#ffffff" />
          </View>
          <Button label={M.gonder} press={() => { if (vote !== null) send(vote, true); }} busy={busy} off={!changed} kind="sade" />
        </View>
      )}
      {saved && !editing && (
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', alignItems: 'center', columnGap: 12 }}>
          <Ui>{saved.note || saved.shared ? M.notAlindi : M.tesekkur}</Ui>
          <Pressable onPress={() => setEditing(true)} accessibilityRole="button" style={{ minHeight: 44, justifyContent: 'center' }}><Ui bold color={c.primary}>{M.degistirin}</Ui></Pressable>
        </View>
      )}
      <Fault text={error} />
    </View>
  );
}

function Report({ where, done }: { where: Where; done: () => void }) {
  const { c } = useTheme();
  const [reason, setReason] = useState('');
  const [note, setNote] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const send = async () => {
    setBusy(true); setError('');
    try { await sendReport(where, reason, note.trim()); done(); ask(M.bildirildi); }
    catch (e) { setError(e instanceof Error ? e.message : M.baglanti); setBusy(false); }
  };
  return (
    <View>
      <Ui size={15} color={c.text} style={{ marginBottom: 10 }}>{M.bildirNot}</Ui>
      {Object.entries(M.sebepler).map(([key, label]) => (
        <Pressable key={key} onPress={() => setReason(key)} accessibilityRole="radio" accessibilityState={{ checked: reason === key }}
          style={{ minHeight: 50, paddingHorizontal: 14, justifyContent: 'center', borderRadius: 12, borderWidth: 1, marginTop: 8, borderColor: reason === key ? c.primary : c.line, backgroundColor: reason === key ? c.mark : c.card }}>
          <Ui size={15.5} bold={reason === key} color={reason === key ? c.primary : c.text}>{label}</Ui>
        </Pressable>
      ))}
      <Field label={M.bildirEk} value={note} onChangeText={setNote} multiline maxLength={1000} />
      <Fault text={error} />
      <Button label={M.gonder} press={send} busy={busy} off={!reason} style={{ marginTop: 16 }} />
    </View>
  );
}
