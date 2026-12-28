/**
 * Alıntı kartının kıvrık köşesi (S32): alıntıya dokunulabildiğini gösterir. Köşe Arapçada da sağdadır, dokununca kaynak
 * hemen açılır (kullanıcının kararları, 2026-12-28). Sitedeki eşi `sohbet.css` › `.alinti::after`.
 */
import { View } from 'react-native';
import Svg, { Defs, LinearGradient, Path, Stop } from 'react-native-svg';
import { mix, useTheme } from './tema';

const SIZE = 22;

/** Kartın sağ üst köşesine eklenir. Kimlikler sabittir: her köşenin çizimi kendi `Svg`'sindedir. */
export function Kivrim() {
  const { c } = useTheme();
  return (
    <View pointerEvents="none" style={{ position: 'absolute', right: -1, top: -1 }} importantForAccessibility="no-hide-descendants" accessibilityElementsHidden>
      <Svg width={SIZE + 2} height={SIZE + 2} viewBox={`-1 -1 ${SIZE + 2} ${SIZE + 2}`}>
        <Defs>
          <LinearGradient id="arka" x1={11} y1={11} x2={0} y2={22} gradientUnits="userSpaceOnUse">
            <Stop offset="0" stopColor={mix(c.mark, '#000000', 0.82)} />
            <Stop offset="0.3" stopColor={mix(c.mark, '#ffffff', 0.8)} />
            <Stop offset="1" stopColor={c.mark} />
          </LinearGradient>
          <LinearGradient id="golge" x1={11} y1={11} x2={22} y2={0} gradientUnits="userSpaceOnUse">
            <Stop offset="0" stopColor="#000000" stopOpacity="0.16" />
            <Stop offset="1" stopColor="#000000" stopOpacity="0" />
          </LinearGradient>
        </Defs>
        {/* kartın dışında kalan uç, altta sonraki sayfa, üstte kıvrılan parça */}
        <Path d="M10 -1H23V12H22A12 12 0 0 0 10 0Z" fill={c.bg} />
        <Path d="M0 0H10A12 12 0 0 1 22 12V22Z" fill={c.soft} />
        <Path d="M0 0H10A12 12 0 0 1 22 12V22Z" fill="url(#golge)" />
        <Path d="M0 0.5H10A11.5 11.5 0 0 1 21.5 12V22" fill="none" stroke={c.line} />
        <Path d="M0 14.5V0L22 22H7.5Q0 22 0 14.5Z" fill="url(#arka)" stroke={c.primary} strokeWidth={1.2} strokeLinejoin="round" />
      </Svg>
    </View>
  );
}
