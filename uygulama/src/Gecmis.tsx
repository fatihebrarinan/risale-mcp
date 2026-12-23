/** Konuşmalar: hesapta saklananlar (açma, ad değiştirme, silme), hesapsızda telefondaki son konuşma. */
import { useEffect, useState } from 'react';
import { ActivityIndicator, Pressable, View } from 'react-native';
import { deleteConversation, getConversations, renameConversation, type Listed } from './api';
import { Ui } from './Bloklar';
import { M } from './metin';
import { ask, Button, Fault, Field, IconButton, Page } from './Parca';
import { useTheme } from './tema';
import { localTurns, saveLocalTurns } from './yerel';

type Props = { open: boolean; close: () => void; email: string | null; pick: (id: string) => void; pickLocal: () => void; removed: (id: string | null) => void; signIn: () => void };

export function History(p: Props) {
  return <Page title={M.gecmis} open={p.open} close={p.close}>{p.open && <List {...p} />}</Page>;
}

const day = (ts: number) => new Date(ts * 1000).toLocaleDateString('tr-TR', { day: 'numeric', month: 'long', year: 'numeric' });

function List({ email, pick, pickLocal, removed, signIn }: Props) {
  const { c } = useTheme();
  const [rows, setRows] = useState<Listed[] | null>(null);
  const [local, setLocal] = useState(() => localTurns());
  const [error, setError] = useState('');
  const [editing, setEditing] = useState<{ id: string; title: string } | null>(null);
  const load = () => { setError(''); getConversations().then(setRows, (e) => setError(e.message)); };
  useEffect(() => { if (email) load(); }, [email]);

  const attempt = (work: Promise<unknown>, then: () => void) => work.then(then, (e) => setError(e.message));
  const remove = (r: Listed) => ask(M.konusmaSilinsin, r.title, [
    { text: M.sil, danger: true, press: () => attempt(deleteConversation({ id: r.id }), () => { setRows((all) => all?.filter((x) => x.id !== r.id) ?? null); removed(r.id); }) },
    { text: M.vazgec },
  ]);
  const rename = () => {
    if (!editing?.title.trim()) return;
    const { id, title } = { ...editing, title: editing.title.trim() };
    attempt(renameConversation(id, title), () => { setRows((all) => all?.map((x) => (x.id === id ? { ...x, title } : x)) ?? null); setEditing(null); });
  };
  const card = { borderRadius: 12, borderWidth: 1, borderColor: c.line, backgroundColor: c.card, marginBottom: 10 } as const;

  return (
    <View>
      {local.length > 0 && (
        <View style={[card, { flexDirection: 'row', alignItems: 'center', overflow: 'hidden' }]}>
          <Pressable onPress={pickLocal} android_ripple={{ color: c.soft }} accessibilityRole="button" style={{ flex: 1, padding: 14 }}>
            <Ui size={15.5} color={c.text}>{local[0].question}</Ui>
            <Ui size={12.5}>{M.telefondaki(local.length)}</Ui>
          </Pressable>
          <IconButton name="sil" size={20} color={c.muted} label={M.silinsin(local[0].question)} press={() => ask(M.konusmaSilinsin, local[0].question, [
            { text: M.sil, danger: true, press: () => { saveLocalTurns([]); setLocal([]); removed(null); } },
            { text: M.vazgec },
          ])} />
        </View>
      )}
      {!email && (
        <View style={[card, { padding: 16, marginTop: 6 }]}>
          <Ui size={16} bold color={c.text}>{M.saklansin}</Ui>
          <Ui size={14.5} style={{ marginVertical: 8 }}>{M.saklansinNot}</Ui>
          <Button label={M.girisYap} press={signIn} />
        </View>
      )}
      <Fault text={error} />
      {!!error && !rows && <Button label={M.yeniden} press={load} kind="sade" style={{ marginTop: 10 }} />}
      {!!email && !rows && !error && <ActivityIndicator color={c.primary} style={{ margin: 24 }} />}
      {rows?.length === 0 && <Ui size={15}>{M.gecmisBos}</Ui>}
      {rows?.map((r) => (editing?.id === r.id ? (
        <View key={r.id} style={[card, { padding: 14 }]}>
          <Field label={M.konusmaAdi} value={editing.title} onChangeText={(title) => setEditing({ id: r.id, title })} maxLength={120} autoFocus onSubmitEditing={rename} />
          <View style={{ flexDirection: 'row', gap: 8, marginTop: 10 }}>
            <Button label={M.vazgec} press={() => setEditing(null)} kind="sade" style={{ flex: 1 }} />
            <Button label={M.kaydet} press={rename} off={!editing.title.trim()} style={{ flex: 1 }} />
          </View>
        </View>
      ) : (
        <View key={r.id} style={[card, { flexDirection: 'row', alignItems: 'center', overflow: 'hidden' }]}>
          <Pressable onPress={() => pick(r.id)} android_ripple={{ color: c.soft }} accessibilityRole="button" style={{ flex: 1, padding: 14 }}>
            <Ui size={15.5} color={c.text}>{r.title}</Ui>
            <Ui size={12.5}>{day(r.updated)}</Ui>
          </Pressable>
          <IconButton name="duzenle" size={20} color={c.muted} label={M.adDegistir(r.title)} press={() => setEditing({ id: r.id, title: r.title })} />
          <IconButton name="sil" size={20} color={c.muted} label={M.silinsin(r.title)} press={() => remove(r)} />
        </View>
      )))}
    </View>
  );
}
