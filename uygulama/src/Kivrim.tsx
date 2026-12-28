/**
 * Alıntı kartının kıvrık köşesi ve çevrilen sayfası (S32). Sitedeki eşi `sohbet.js` › "alıntının sayfası", hesap aynıdır:
 * sağ üst köşe C=(w,0), P=(w-a,b) noktasına çekilir, kat yeri CP'nin orta dikmesidir. Köşe Arapçada da sağdadır, metin
 * sayfa çevrildikten sonra açılır (kullanıcının kararları, 2026-12-28).
 */
import { useEffect, useRef, useState } from 'react';
import { View } from 'react-native';
import Svg, { ClipPath, Defs, G, LinearGradient, Path, Rect, Stop } from 'react-native-svg';
import { mix, useTheme } from './tema';

type Point = [number, number];
const REST: Point = [22, 22];
const TURN_MS = 380;
// çevrilen sayfa kartın dışına da taşar: çizim alanı soldan ekranın kenarına, alttan sayfanın sarktığı yere kadardır
const LEFT = 20, TOP = 4, BOTTOM = 70;
let count = 0;

function paths(w: number, h: number, a: number, b: number) {
  const len = Math.hypot(a, b), n: Point = [a / len, -b / len], mid: Point = [w - a / 2, b / 2];
  const side = (p: Point) => (p[0] - mid[0]) * n[0] + (p[1] - mid[1]) * n[1];
  const box: Point[] = [[0, 0], [w, 0], [w, h], [0, h]], gone: Point[] = [];
  box.forEach((p, i) => {
    const q = box[(i + 1) % 4], x = side(p), y = side(q);
    if (x >= 0) gone.push(p);
    if (x * y < 0) gone.push([p[0] + ((q[0] - p[0]) * x) / (x - y), p[1] + ((q[1] - p[1]) * x) / (x - y)]);
  });
  const back = gone.map((p): Point => { const d = 2 * side(p); return [p[0] - d * n[0], p[1] - d * n[1]]; });
  const line = (pts: Point[]) => pts.map((p) => `${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join('L');
  const tip = gone.findIndex((p) => p[0] === w && p[1] === 0), size = back.length;
  const near = (q: Point): Point => {
    const t = back[tip], d = Math.hypot(q[0] - t[0], q[1] - t[1]) || 1, r = Math.min(6 + len * 0.05, d * 0.45) / d;
    return [t[0] + (q[0] - t[0]) * r, t[1] + (q[1] - t[1]) * r];
  };
  const rest = Array.from({ length: size - 1 }, (_, i) => back[(tip + 1 + i) % size]);
  const from = near(rest[0]), to = near(rest[size - 2]);
  return { mid, n, len, gone: `M${line(gone)}Z`, back: `M${line([from, ...rest, to])}Q${line([back[tip]])} ${line([from])}Z` };
}

/** Kartın üstüne eklenir (`w`, `h` kartın ölçüsü). `turning` olunca sayfayı çevirir, bitince `done` çağrılır. */
export function Kivrim({ w, h, turning, done }: { w: number; h: number; turning: boolean; done: () => void }) {
  const { c } = useTheme();
  const [id] = useState(() => `kv${++count}`);
  const [at, setAt] = useState(0);                             // çevrilen sayfanın yolu, 0–1
  const end = useRef(done);
  end.current = done;
  useEffect(() => {
    if (!turning) { setAt(0); return; }
    let start = 0;
    let frame = requestAnimationFrame(function step(now) {
      start ||= now;
      const q = Math.min(1, (now - start) / TURN_MS);
      setAt(q);
      if (q < 1) frame = requestAnimationFrame(step); else end.current();
    });
    return () => cancelAnimationFrame(frame);
  }, [turning]);

  const e = at < 0.5 ? 2 * at * at : 1 - (2 - 2 * at) ** 2 / 2;
  const a = REST[0] + (2 * w - REST[0]) * e;
  const b = REST[1] * (1 - e) + Math.sin(Math.PI * e) * Math.min(h * 0.3, 60) + 0.01;
  const p = paths(w, h, a, b);
  const run = (r: number) => ({ x1: p.mid[0], y1: p.mid[1], x2: p.mid[0] + p.n[0] * r, y2: p.mid[1] + p.n[1] * r, gradientUnits: 'userSpaceOnUse' as const });
  // dururken yalnız köşe çizilir: uzun cevapta her karta tam boy çizim alanı açılmaz
  const area = turning ? { x: -LEFT, y: -TOP, width: w + LEFT + TOP, height: h + TOP + BOTTOM } : { x: w - 28, y: -TOP, width: 28 + TOP, height: 32 };
  const lines = Array.from({ length: Math.max(0, Math.floor((h - 24) / 28)) }, (_, k) => {        // kat yerinden başlar
    const y = 26 + k * 28, x = Math.max(16, p.mid[0] - ((y - p.mid[1]) * p.n[1]) / p.n[0]);
    return x < w - 16 ? `M${x.toFixed(1)} ${y}H${w - 16}` : '';
  }).join('');
  return (
    <View pointerEvents="none" style={{ position: 'absolute', left: area.x, top: area.y }} importantForAccessibility="no-hide-descendants" accessibilityElementsHidden>
      <Svg width={area.width} height={area.height} viewBox={`${area.x} ${area.y} ${area.width} ${area.height}`}>
        <Defs>
          <LinearGradient id={`${id}a`} {...run(-Math.min(p.len / 2, 90))}>
            <Stop offset="0" stopColor={mix(c.mark, '#000000', 0.82)} />
            <Stop offset="0.3" stopColor={mix(c.mark, '#ffffff', 0.8)} />
            <Stop offset="1" stopColor={c.mark} />
          </LinearGradient>
          <LinearGradient id={`${id}b`} {...run(Math.min(p.len / 2, 40))}>
            <Stop offset="0" stopColor="#000000" stopOpacity="0.16" />
            <Stop offset="1" stopColor="#000000" stopOpacity="0" />
          </LinearGradient>
          <ClipPath id={`${id}c`}><Rect width={w} height={h} rx={12} /></ClipPath>
        </Defs>
        {/* Kalkan parçanın altında bir sonraki sayfa. Kırpma kartın sabit yuvarlak kenarıdır: react-native-svg değişen
            kırpmayı yeniden çizmiyor, bu yüzden giden parça kırpılmaz, kendi yoluyla boyanır. */}
        <G clipPath={`url(#${id}c)`}>
          <Path d={p.gone} fill={c.soft} />
          {turning && !!lines && <Path d={lines} stroke={c.line} strokeWidth={1.5} />}
          <Path d={p.gone} fill={`url(#${id}b)`} />
          <Rect x={0.5} y={0.5} width={w - 1} height={h - 1} rx={11.5} fill="none" stroke={c.line} />
        </G>
        <Path d={p.back} fill={`url(#${id}a)`} stroke={c.primary} strokeWidth={1.2} strokeLinejoin="round" opacity={at > 0.75 ? (1 - at) * 4 : 1} />
      </Svg>
    </View>
  );
}
