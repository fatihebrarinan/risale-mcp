/** Hesap, görünüm, paylaşımlar ve belgeler. */
import Constants from 'expo-constants';
import { useEffect, useState } from 'react';
import { Linking, Pressable, Switch, Text, View } from 'react-native';
import { deleteAccount, deleteConversation, getMe, getShares, logout, setKeep, unshare, type Config, type Me } from './api';
import { Ui, useScript } from './Bloklar';
import { M, type LangChoice } from './metin';
import { ask, Button, Fault, Field, Group, IconButton, Page, Row, Segment } from './Parca';
import { SCALES, useTheme, type Mode } from './tema';
import { localShares, saveLocalShares } from './yerel';

type Props = { open: boolean; close: () => void; email: string | null; config: Config | null; signIn: () => void; left: () => void; wiped: () => void; kept: (on: boolean) => void };

export function Settings(p: Props) {
  return <Page title={M.ayarlar} open={p.open} close={p.close}>{p.open && <Body {...p} />}</Page>;
}

function Body({ email, config, signIn, left, wiped, kept }: Props) {
  const go = (url: string) => () => { Linking.openURL(url).catch(() => {}); };
  return (
    <View>
      {email ? <Account email={email} left={left} wiped={wiped} kept={kept} /> : (
        <Group title={M.hesap}>
          <View style={{ padding: 16 }}>
            <Ui size={14.5} style={{ marginBottom: 12 }}>{M.saklansinNot}</Ui>
            <Button label={M.girisYap} press={signIn} />
          </View>
        </Group>
      )}
      <Group title={M.gorunum}><Appearance /></Group>
      <Group title={M.dilSec}><Language /></Group>
      <Shares email={email} />
      {config && (
        <Group title={M.belgeler}>
          <Row first label={M.hakkinda} press={go(config.links.about)} role="link" />
          <Row label={M.gizlilik} press={go(config.links.privacy)} role="link" />
          <Row label={M.sartlar} press={go(config.links.terms)} role="link" />
          <Row label={M.destek} press={go(`mailto:${config.support}`)} role="link" />
        </Group>
      )}
      <Ui size={13} style={{ textAlign: 'center' }}>{M.yapayZeka}</Ui>
      <Ui size={13} style={{ textAlign: 'center' }}>{M.surum(Constants.expoConfig?.version ?? '')}</Ui>
    </View>
  );
}

function Appearance() {
  const { c, mode, text, arabic, change } = useTheme();
  const script = useScript();
  const stepper = (label: string, value: number, set: (n: number) => void) => (
    <View style={{ flexDirection: 'row', alignItems: 'center', marginTop: 10 }} accessibilityLabel={`${label} ${Math.round(SCALES[value] * 100)}`}>
      <Ui size={15} color={c.text} style={{ flex: 1 }}>{label}</Ui>
      <Button label="−" press={() => set(value - 1)} off={value === 0} kind="sade" />
      <Ui size={15} color={c.text} style={{ minWidth: 60, paddingHorizontal: 6, textAlign: 'center' }}>{M.yuzde(Math.round(SCALES[value] * 100))}</Ui>
      <Button label="+" press={() => set(value + 1)} off={value === SCALES.length - 1} kind="sade" />
    </View>
  );
  return (
    <View style={{ padding: 16 }}>
      <Segment wide label={M.gorunum} options={Object.entries(M.temalar) as [Mode, string][]} value={mode} pick={(m) => change({ mode: m })} />
      {stepper(M.yaziBoyu, text, (n) => change({ text: n }))}
      {stepper(M.arapcaBoyu, arabic, (n) => change({ arabic: n }))}
      <View style={{ marginTop: 12, padding: 14, borderRadius: 12, backgroundColor: c.bg }} accessibilityElementsHidden importantForAccessibility="no-hide-descendants">
        <Text style={script('quran')}>بِسْمِ اللّٰهِ الرَّحْمٰنِ الرَّح۪يمِ</Text>
        <Text style={script('latin')}>{M.ornekYazi}</Text>
      </View>
    </View>
  );
}

function Language() {
  const { choice, change } = useTheme();
  return (
    <View style={{ padding: 16 }}>
      <Segment wide label={M.dilSec} options={Object.entries(M.diller) as [LangChoice, string][]} value={choice} pick={(l) => change({ choice: l })} />
    </View>
  );
}

function Account({ email, left, wiped, kept }: { email: string; left: () => void; wiped: () => void; kept: (on: boolean) => void }) {
  const { c } = useTheme();
  const [me, setMe] = useState<Me | null>(null);
  const [error, setError] = useState('');
  const [closing, setClosing] = useState(false);
  const [proof, setProof] = useState('');
  const [busy, setBusy] = useState(false);
  useEffect(() => { getMe().then(setMe, (e) => setError(e.message)); }, []);
  const own = me && !me.guest ? me : null;

  const keep = (on: boolean) => {
    if (!own) return;
    setMe({ ...own, keep: on }); setError('');
    setKeep(on).then(() => kept(on), (e) => { setMe({ ...own, keep: !on }); setError(e.message); });
  };
  const wipe = () => ask(M.hepsiSilinsin, M.hepsiSilinsinNot, [
    { text: M.hepsiniSil, danger: true, press: () => { deleteConversation({ all: true }).then(wiped, (e) => setError(e.message)); } },
    { text: M.vazgec },
  ]);
  const erase = async () => {
    setBusy(true); setError('');
    try { await deleteAccount(own?.has_password === false ? { email: proof.trim() } : { password: proof }); left(); ask(M.hesapSilindi); }
    catch (e) { setError(e instanceof Error ? e.message : M.baglanti); setBusy(false); }
  };
  return (
    <Group title={M.hesap}>
      <View style={{ padding: 16 }}>
        <Ui size={15.5} bold color={c.text}>{email}</Ui>
        {typeof own?.remaining === 'number' && <Ui size={13.5}>{M.kalan(own.remaining)}</Ui>}
        <View style={{ flexDirection: 'row', alignItems: 'center', gap: 12, marginTop: 14, marginBottom: 4 }}>
          <Ui size={15.5} color={c.text} style={{ flex: 1 }}>{M.sakla}</Ui>
          <Switch value={!!own?.keep} disabled={!own} onValueChange={keep} accessibilityLabel={M.sakla} trackColor={{ true: c.primary, false: c.line }} thumbColor="#ffffff" />
        </View>
        <Ui size={13}>{M.saklaNot}</Ui>
        <Fault text={error} />
      </View>
      <Row label={M.cikis} press={() => { logout().then(left); }} />
      <Row label={M.hepsiniSil} press={wipe} danger icon="sil" />
      {!closing ? <Row label={M.hesabiSil} press={() => { if (own) setClosing(true); }} danger icon="sil" /> : (
        <View style={{ padding: 16, borderTopWidth: 1, borderColor: c.line }}>
          <Ui size={14.5} color={c.text}>{M.hesabiSilNot}</Ui>
          {own?.has_password
            ? <Field label={M.parolaniz} value={proof} onChangeText={setProof} secureTextEntry autoCapitalize="none" autoComplete="current-password" />
            : <Field label={M.epostaYazin} value={proof} onChangeText={setProof} keyboardType="email-address" autoCapitalize="none" autoCorrect={false} />}
          <View style={{ flexDirection: 'row', gap: 8, marginTop: 12 }}>
            <Button label={M.vazgec} press={() => { setClosing(false); setProof(''); }} kind="sade" style={{ flex: 1 }} />
            <Button label={M.kaliciSil} press={erase} busy={busy} off={!proof} kind="tehlike" style={{ flex: 1 }} />
          </View>
        </View>
      )}
    </Group>
  );
}

function Shares({ email }: { email: string | null }) {
  const { c } = useTheme();
  const [rows, setRows] = useState<{ id: string; url: string; title: string; key?: string }[]>(() => localShares());
  const [error, setError] = useState('');
  useEffect(() => { if (email) getShares().then((all) => setRows([...all, ...localShares()]), () => {}); }, [email]);
  if (!rows.length) return null;
  const remove = (r: (typeof rows)[number]) => ask(M.paylasimKalksin, M.paylasimKalksinNot, [
    { text: M.kaldir, danger: true, press: () => {
      unshare(r.id, r.key).then(() => {
        if (r.key) saveLocalShares(localShares().filter((x) => x.id !== r.id));
        setRows((all) => all.filter((x) => x.id !== r.id));
      }, (e) => setError(e.message));
    } },
    { text: M.vazgec },
  ]);
  return (
    <Group title={M.paylasimlar}>
      {!!error && <View style={{ paddingHorizontal: 16, paddingBottom: 14 }}><Fault text={error} /></View>}
      {rows.map((r, i) => (
        <View key={r.id} style={{ flexDirection: 'row', alignItems: 'center', borderTopWidth: i ? 1 : 0, borderColor: c.line }}>
          <Pressable onPress={() => Linking.openURL(r.url).catch(() => {})} accessibilityRole="link" style={{ flex: 1, minHeight: 52, justifyContent: 'center', paddingLeft: 16 }}><Ui size={15.5} color={c.text} lines={2}>{r.title}</Ui></Pressable>
          <IconButton name="sil" size={18} color={c.bad} label={`${M.kaldir}: ${r.title}`} press={() => remove(r)} />
        </View>
      ))}
    </Group>
  );
}
