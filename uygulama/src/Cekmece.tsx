/** Kenardan açılan panel (sitedeki çekmecenin aynısı): solda konuşmalar, sağda Kaynaklar. Perdeye dokununca, geri düğmesiyle
 *  ya da kenara sürükleyince kapanır. */
import { useEffect, useRef, useState, type ReactNode } from 'react';
import { AccessibilityInfo, Animated, BackHandler, Easing, PanResponder, Pressable, StyleSheet, useWindowDimensions, View } from 'react-native';
import { useTheme } from './tema';

export function Drawer({ side, open, close, share, most, background, children }: { side: 'left' | 'right'; open: boolean; close: () => void; share: number; most: number; background: string; children: ReactNode }) {
  const { c } = useTheme();
  const width = Math.min(useWindowDimensions().width * share, most);
  const [shown, setShown] = useState(open);                    // kapanış hareketi bitene kadar çizilir
  const at = useRef(new Animated.Value(0)).current;            // 0 kapalı, 1 açık
  const still = useRef(false);                                 // sistemde hareketler azaltılmış
  const now = useRef({ width, close });
  now.current = { width, close };

  useEffect(() => { AccessibilityInfo.isReduceMotionEnabled().then((v) => { still.current = v; }, () => {}); }, []);
  const move = (to: number, done?: () => void) =>
    Animated.timing(at, { toValue: to, duration: still.current ? 0 : 220, easing: Easing.out(Easing.cubic), useNativeDriver: true }).start(({ finished }) => { if (finished) done?.(); });
  useEffect(() => {
    if (open) { setShown(true); move(1); } else move(0, () => setShown(false));
  }, [open]);
  useEffect(() => {
    if (!open) return;
    const back = BackHandler.addEventListener('hardwareBackPress', () => { now.current.close(); return true; });
    return () => back.remove();
  }, [open]);

  const sign = side === 'left' ? -1 : 1;
  const pan = useRef(PanResponder.create({
    onMoveShouldSetPanResponder: (_, g) => g.dx * sign > 12 && Math.abs(g.dx) > 2 * Math.abs(g.dy),
    onPanResponderMove: (_, g) => at.setValue(Math.min(1, Math.max(0, 1 - (g.dx * sign) / now.current.width))),
    onPanResponderRelease: (_, g) => { if (g.dx * sign > now.current.width * 0.3 || g.vx * sign > 0.5) now.current.close(); else move(1); },
    onPanResponderTerminate: () => move(1),
  })).current;

  if (!shown) return null;
  return (
    <View style={StyleSheet.absoluteFill} accessibilityViewIsModal {...pan.panHandlers}>
      <Animated.View style={[StyleSheet.absoluteFill, { backgroundColor: '#000', opacity: at.interpolate({ inputRange: [0, 1], outputRange: [0, 0.35] }) }]}>
        <Pressable style={{ flex: 1 }} onPress={close} importantForAccessibility="no" />
      </Animated.View>
      <Animated.View style={{ position: 'absolute', top: 0, bottom: 0, [side]: 0, width, backgroundColor: background, borderColor: c.line, [side === 'left' ? 'borderRightWidth' : 'borderLeftWidth']: 1,
        boxShadow: `${-6 * sign}px 0px 24px rgba(0,0,0,0.18)`, transform: [{ translateX: at.interpolate({ inputRange: [0, 1], outputRange: [sign * (width + 30), 0] }) }] }}>
        {children}
      </Animated.View>
    </View>
  );
}
