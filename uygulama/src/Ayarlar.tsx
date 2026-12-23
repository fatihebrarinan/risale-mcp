/** Hesap, görünüm, paylaşımlar ve belgeler. */
import Constants from 'expo-constants';
import { useEffect, useState } from 'react';
import { Linking, Pressable, Switch, Text, View } from 'react-native';
import { deleteAccount, deleteConversation, getMe, getShares, logout, setKeep, unshare, type Config, type Me } from './api';
import { Ui, useScript } from './Bloklar';
import { M } from './metin';
import { ask, Button, Fault, Field, IconButton, Page, Title } from './Parca';
import { SCALES, useTheme, type Mode } from './tema';
import { localShares, saveLocalShares } from './yerel';

type Props = { open: boolean; close: () => void; email: string | null; config: Config | null; signIn: () => void; left: () => void; wiped: () => void; kept: (on: boolean) => void };

export function Settings(p: Props) {
  return <Page title={M.ayarlar} open={p.open} close={p.close}>{p.open && <Body {...p} />}</Page>;
}

function Body({ email, config, signIn, left, wiped, kept }: Props) {
  const { c } = useTheme();
  return (
    <View>
      <Title>{M.gorunum}</Title>
      <Appearance />
      <Title>{M.hesap}</Title>
      {email ? <Account email={email} left={left} wiped={wiped} kept={kept} /> : (
        <View>
          <Ui size={14.5} style={{ marginBottom: 12 }}>{M.saklansinNot}</Ui>
          <Button label={M.girisYap} press={signIn} />
        </View>
      )}
      <Shares email={email} />
      <Title>{M.belgeler}</Title>
      {config && ([[M.hakkinda, config.links.about], [M.gizlilik, config.links.privacy], [M.sartlar, config.links.terms], [M.destek, `mailto:${config.support}`]] as const).map(([label, url]) => (
        <Pressable key={label} onPress={() => Linking.openURL(url).catch(() => {})} accessibilityRole="link" style={{ minHeight: 48, justifyContent: 'center' }}><Ui size={15.5} color={c.primary}>{label}</Ui></Pressable>
      ))}
      <Ui size={13} style={{ marginTop: 12 }}>{M.surum(Constants.expoConfig?.version ?? '')}</Ui>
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
      <Ui size={15} color={c.text} style={{ minWidth: 60, paddingHorizontal: 6, textAlign: 'center' }}>{`%${Math.round(SCALES[value] * 100)}`}</Ui>
      <Button label="+" press={() => set(value + 1)} off={value === SCALES.length - 1} kind="sade" />
    </View>
  );
  return (
    <View>
      <View style={{ flexDirection: 'row', gap: 6, marginTop: 6 }}>
        {(Object.keys(M.temalar) as Mode[]).map((m) => (
          <Pressable key={m} onPress={() => change({ mode: m })} accessibilityRole="radio" accessibilityState={{ checked: mode === m }}
            style={{ flex: 1, minHeight: 46, borderRadius: 12, borderWidth: 1, borderColor: mode === m ? c.primary : c.line, backgroundColor: mode === m ? c.mark : 'transparent', alignItems: 'center', justifyContent: 'center' }}>
            <Ui size={15} bold={mode === m} color={mode === m ? c.primary : c.text}>{M.temalar[m]}</Ui>
          </Pressable>
        ))}
      </View>
      {stepper(M.yaziBoyu, text, (n) => change({ text: n }))}
      {stepper(M.arapcaBoyu, arabic, (n) => change({ arabic: n }))}
      <View style={{ marginTop: 12, padding: 14, borderRadius: 12, borderWidth: 1, borderColor: c.line, backgroundColor: c.card }} accessibilityElementsHidden importantForAccessibility="no-hide-descendants">
        <Text style={script('quran')}>بِسْمِ اللّٰهِ الرَّحْمٰنِ الرَّح۪يمِ</Text>
        <Text style={script('latin')}>{M.ornekYazi}</Text>
      </View>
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
    <View>
      <Ui size={15.5} color={c.text}>{email}</Ui>
      {typeof own?.remaining === 'number' && <Ui size={13.5}>{M.kalan(own.remaining)}</Ui>}
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 12, marginTop: 14 }}>
        <Ui size={15} color={c.text} style={{ flex: 1 }}>{M.sakla}</Ui>
        <Switch value={!!own?.keep} disabled={!own} onValueChange={keep} accessibilityLabel={M.sakla} trackColor={{ true: c.primary, false: c.line }} thumbColor="#ffffff" />
      </View>
      <Ui size={13}>{M.saklaNot}</Ui>
      <Fault text={error} />
      <Button label={M.hepsiniSil} press={wipe} kind="tehlike" style={{ marginTop: 14 }} />
      <Button label={M.cikis} press={() => { logout().then(left); }} kind="sade" style={{ marginTop: 10 }} />
      {!closing ? <Button label={M.hesabiSil} press={() => setClosing(true)} off={!own} kind="tehlike" style={{ marginTop: 10 }} /> : (
        <View style={{ marginTop: 14, padding: 14, borderRadius: 12, borderWidth: 1, borderColor: c.bad }}>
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
    </View>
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
    <View>
      <Title>{M.paylasimlar}</Title>
      <Fault text={error} />
      {rows.map((r) => (
        <View key={r.id} style={{ flexDirection: 'row', alignItems: 'center' }}>
          <Pressable onPress={() => Linking.openURL(r.url).catch(() => {})} accessibilityRole="link" style={{ flex: 1, paddingVertical: 12 }}><Ui size={15} color={c.primary}>{r.title}</Ui></Pressable>
          <IconButton name="sil" size={20} color={c.muted} label={`${M.kaldir}: ${r.title}`} press={() => remove(r)} />
        </View>
      ))}
    </View>
  );
}
