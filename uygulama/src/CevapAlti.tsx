/** Cevabın altı: paylaşma, "Aradığınızı buldunuz mu?", bildirme (Google Play'in yapay zekâ içeriği şartı). */
import { useState } from 'react';
import { Pressable, Share, Switch, View } from 'react-native';
import { sendFeedback, sendReport, share, type Vote, type Where } from './api';
import type { Turn } from './api-v1';
import { Ui } from './Bloklar';
import { M } from './metin';
import { ask, Button, Fault, Field, Icon, Page } from './Parca';
import { useTheme } from './tema';
import { localShares, saveLocalShares } from './yerel';

type Props = { last: boolean; where: Where; question: string; voted: Vote | null; earlier: Turn[] | null; index: number };

/** `earlier`: saklanmayan konuşmada bu cevaba kadarki turlar (kendisi dahil), saklanan konuşmada null. */
export function AnswerFoot({ last, where, question, voted, earlier, index }: Props) {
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
      {(last || voted !== null) && <Feedback where={where} voted={voted} />}
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', columnGap: 18 }}>
        {action('paylas', M.paylas, choose)}
        {action('bildir', M.bildir, () => setReporting(true))}
      </View>
      <Fault text={error} />
      <Page title={M.bildir} open={reporting} close={() => setReporting(false)}>{reporting && <Report where={where} done={() => setReporting(false)} />}</Page>
    </View>
  );
}

function Feedback({ where, voted }: { where: Where; voted: Vote | null }) {
  const { c } = useTheme();
  const [vote, setVote] = useState<Vote | null>(voted);
  const [id, setId] = useState<number>();
  const [note, setNote] = useState('');
  const [withText, setWithText] = useState(false);
  const [state, setState] = useState<'' | 'oy' | 'not'>(voted === null ? '' : 'not');   // not: tamam, artık değişmez
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const send = async (v: Vote, extra: boolean) => {
    const before = vote;
    setVote(v); setError(''); setBusy(true);
    try {
      setId(await sendFeedback(where, v, id, extra ? note.trim() : undefined, extra && withText));
      setState(extra ? 'not' : 'oy');
    } catch (e) { if (!extra) setVote(before); setError(e instanceof Error ? e.message : M.baglanti); }
    setBusy(false);
  };
  const done = state === 'not';
  return (
    <View>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', alignItems: 'center', gap: 7, marginBottom: 6 }}>
        <Ui size={15.5} bold color={c.text} style={{ width: '100%' }}>{M.bulduMu}</Ui>
        {M.oylar.map(([v, label]) => (
          <Pressable key={v} onPress={() => { if (v !== vote) send(v, false); }} disabled={busy || done} accessibilityRole="radio" accessibilityState={{ checked: vote === v, disabled: busy || done }}
            hitSlop={{ top: 3, bottom: 3 }} style={{ minHeight: 40, paddingHorizontal: 18, justifyContent: 'center', borderRadius: 999, borderWidth: 1, borderColor: vote === v ? c.primary : c.line, backgroundColor: vote === v ? c.mark : c.card, opacity: done && vote !== v ? 0.45 : 1 }}>
            <Ui size={15} bold={vote === v} color={c.text}>{label}</Ui>
          </Pressable>
        ))}
      </View>
      {state === 'oy' && (
        <View style={{ paddingBottom: 10 }}>
          <Field label={M.tesekkur} value={note} onChangeText={setNote} multiline maxLength={1000} placeholder={M.notYazin} />
          <View style={{ flexDirection: 'row', alignItems: 'center', gap: 12, marginVertical: 10 }}>
            <Ui size={13} style={{ flex: 1 }}>{M.cevabiGonder}</Ui>
            <Switch value={withText} onValueChange={setWithText} accessibilityLabel={M.cevabiGonder} trackColor={{ true: c.primary, false: c.line }} thumbColor="#ffffff" />
          </View>
          <Button label={M.gonder} press={() => { if (vote !== null) send(vote, true); }} busy={busy} off={!note.trim() && !withText} kind="sade" />
        </View>
      )}
      {done && <Ui>{note || withText ? M.notAlindi : M.tesekkur}</Ui>}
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
