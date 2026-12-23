/** Giriş, hesap açma ve parola yenileme. Google telefonun kendi hesap seçicisiyle, e-posta 6 haneli kodla. */
import { useEffect, useRef, useState } from 'react';
import { Pressable, View } from 'react-native';
import GoogleGiris from '../modules/google-giris';
import { codeStatus, googleEnter, googleNonce, login, redeem, sendCode, type Config } from './api';
import { Ui } from './Bloklar';
import { M } from './metin';
import { Button, Fault, Field, Page } from './Parca';
import { useTheme } from './tema';

type Step = 'giris' | 'register' | 'reset' | 'kod';

export function SignIn({ open, close, register, config, entered }: { open: boolean; close: () => void; register: boolean; config: Config | null; entered: (email: string) => void }) {
  return <Page title={M.giris} open={open} close={close}>{open && <Form first={register ? 'register' : 'giris'} config={config} entered={entered} />}</Page>;
}

function Form({ first, config, entered }: { first: Step; config: Config | null; entered: (email: string) => void }) {
  const { c } = useTheme();
  const [step, setStep] = useState<Step>(first);
  const [purpose, setPurpose] = useState<'register' | 'reset'>('register');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [code, setCode] = useState('');
  const [note, setNote] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState('');
  const alive = useRef(true);
  useEffect(() => { alive.current = true; return () => { alive.current = false; }; }, []);
  const least = config?.min_password ?? 10;

  const run = async (what: string, work: () => Promise<void>) => {
    setBusy(what); setError('');
    try { await work(); } catch (e) { if (alive.current) setError(e instanceof Error ? e.message : M.baglanti); }
    if (alive.current) setBusy('');
  };
  const go = (s: Step) => { setStep(s); setError(''); setNote(''); setPassword(''); setCode(''); };

  const google = () => run('google', async () => {
    const nonce = await googleNonce();
    let token: string | null;
    // hatanın kodu yalnız ekranda durur, hiçbir yere gönderilmez: bildiren okuyucu bize yazsın diye (0.4.1)
    try { token = await GoogleGiris!.signIn(config!.google_client_id!, nonce); } catch (e) {
      const { code, message } = e as { code?: string; message?: string };
      throw new Error(`${M.googleOlmadi}\n\n[1] ${code ?? ''} ${message ?? e}\n${GoogleGiris!.identity()}`);
    }
    if (!token) return;
    const found = await googleEnter(token, nonce).catch((e) => { throw new Error(`${e.message}\n\n[2] ${e.code ?? ''}`); });
    entered(found);
  });
  const enter = () => run('giris', async () => entered(await login(email.trim(), password)));
  const ask = (why: 'register' | 'reset') => run('kod', async () => {
    const { delivery, minutes } = await sendCode(email.trim(), why);
    setPurpose(why); go('kod'); setNote(M.kodGitti(email.trim(), minutes));
    if (delivery) follow(delivery);
  });
  // e-postanın akıbeti (ulaşmadıysa sebebi) kod beklenirken sorulur
  const follow = async (delivery: string) => {
    for (const wait of [4, 6, 10, 20]) {
      await new Promise((ok) => setTimeout(ok, wait * 1000));
      const got = alive.current ? await codeStatus(delivery).catch(() => null) : { state: 'gone' };
      if (!alive.current || (got && got.state !== 'waiting')) {
        if (alive.current && got?.state === 'failed') setError(M.kodUlasmadi(got.reason, got.help));
        return;
      }
    }
  };
  const finish = () => run('bitir', async () => entered(await redeem(email.trim(), code.trim(), password)));

  const mail = <Field label={M.eposta} value={email} onChangeText={setEmail} keyboardType="email-address" autoCapitalize="none" autoCorrect={false} autoComplete="email" maxLength={200} />;
  const link = (label: string, press: () => void) => <Pressable onPress={press} accessibilityRole="button" style={{ paddingVertical: 14 }}><Ui size={15} bold color={c.primary}>{label}</Ui></Pressable>;

  const withGoogle = !!GoogleGiris && !!config?.google_client_id && <Button label={M.google} press={google} busy={busy === 'google'} off={!!busy} kind="sade" style={{ marginTop: 18 }} />;

  if (step === 'kod') {
    return (
      <View>
        <Ui size={15} color={c.text}>{note}</Ui>
        <Field label={M.kod} value={code} onChangeText={(t) => setCode(t.replace(/\D/g, ''))} keyboardType="number-pad" autoComplete="one-time-code" maxLength={6} />
        <Field label={purpose === 'reset' ? M.yeniParola(least) : M.parolaSec(least)} value={password} onChangeText={setPassword} secureTextEntry autoCapitalize="none" autoComplete="new-password" />
        <Fault text={error} />
        <Button label={purpose === 'reset' ? M.parolayiYenile : M.hesapAc} press={finish} busy={busy === 'bitir'} off={!!busy || code.length < 6 || password.length < least} style={{ marginTop: 18 }} />
        {link(M.yeniKod, () => ask(purpose))}
        {link(M.giriseDon, () => go('giris'))}
      </View>
    );
  }
  if (step !== 'giris') {
    return (
      <View>
        <Ui size={15} color={c.text}>{step === 'register' ? M.kayitNotu : M.yenileNotu}</Ui>
        {step === 'register' && withGoogle}
        {mail}
        <Fault text={error} />
        <Button label={M.kodGonder} press={() => ask(step)} busy={busy === 'kod'} off={!!busy || !email.includes('@')} style={{ marginTop: 18 }} />
        {link(M.giriseDon, () => go('giris'))}
      </View>
    );
  }
  return (
    <View>
      <Ui size={15} color={c.text}>{M.girisNotu}</Ui>
      {withGoogle}
      {mail}
      <Field label={M.parola} value={password} onChangeText={setPassword} secureTextEntry autoCapitalize="none" autoComplete="current-password" onSubmitEditing={enter} />
      <Fault text={error} />
      <Button label={M.girisYap} press={enter} busy={busy === 'giris'} off={!!busy || !email.includes('@') || !password} style={{ marginTop: 18 }} />
      <View style={{ marginTop: 10 }}>
        {link(M.hesapAc, () => go('register'))}
        {link(M.parolaUnuttum, () => go('reset'))}
      </View>
    </View>
  );
}
