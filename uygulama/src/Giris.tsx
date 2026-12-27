/** Giriş, hesap açma ve parola yenileme. Google ve (iPhone'da) Apple telefonun kendi yoluyla (`GirisYollari`), e-posta 6 haneli kodla. */
import { useEffect, useRef, useState } from 'react';
import { Pressable, View } from 'react-native';
import { appleEnter, appleNonce, codeStatus, googleEnter, googleNonce, login, redeem, sendCode, type Config } from './api';
import { Ui } from './Bloklar';
import { apple, google as googleWay } from './GirisYollari';
import { M } from './metin';
import { Button, Fault, Field, Page } from './Parca';
import { useTheme } from './tema';

type Step = 'giris' | 'register' | 'reset' | 'kod';

export function SignIn({ open, close, register, config, entered }: { open: boolean; close: () => void; register: boolean; config: Config | null; entered: (email: string) => void }) {
  return <Page title={M.giris} open={open} close={close}>{open && <Form first={register ? 'register' : 'giris'} config={config} entered={entered} />}</Page>;
}

function Form({ first, config, entered }: { first: Step; config: Config | null; entered: (email: string) => void }) {
  const { c, dark } = useTheme();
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

  const client = config && googleWay?.client(config);
  const google = () => run('google', async () => {
    const nonce = await googleNonce();
    let token: string | null;
    // hatanın kodu yalnız ekranda durur, hiçbir yere gönderilmez: bildiren okuyucu bize yazsın diye (0.4.1)
    try { token = await googleWay!.signIn(client!, nonce); } catch (e) {
      const { code, message } = e as { code?: string; message?: string };
      throw new Error(`${M.googleOlmadi}\n\n[1] ${code ?? ''} ${message ?? e}\n${googleWay!.detail()}`);
    }
    if (!token) return;
    const found = await googleEnter(token, nonce).catch((e) => { throw new Error(`${e.message}\n\n[2] ${e.code ?? ''}`); });
    entered(found);
  });
  const withApple = () => run('apple', async () => {
    const nonce = await appleNonce();
    const key = await apple!.signIn(nonce).catch((e) => { throw new Error(`${M.appleOlmadi}\n\n[1] ${e.code ?? ''} ${e.message ?? e}`); });
    if (key) entered(await appleEnter(key, nonce));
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

  const phone = (<>
    {!!config && !!apple?.ready(config) && <apple.Button press={withApple} dark={dark} off={!!busy} />}
    {!!client && <Button label={M.google} press={google} busy={busy === 'google'} off={!!busy} kind="sade" style={{ marginTop: apple ? 10 : 18 }} />}
  </>);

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
        {step === 'register' && phone}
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
      {phone}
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
