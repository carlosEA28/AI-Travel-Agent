import { View, StyleSheet } from 'react-native';
import Animated, {
  useSharedValue,
  withTiming,
  useAnimatedStyle,
  useAnimatedReaction,
  Easing,
} from 'react-native-reanimated';

import { Colors, Motion, Radius } from '@/constants/theme';
import { useTheme } from '@/hooks/use-theme';
import { useReducedMotion } from '@/hooks/use-reduced-motion';

/**
 * Cartographic route line: open origin circle → short curve → solid destination dot.
 *
 * While listening the ends compress and the line fades — transform/opacity only,
 * no SVG path rewrites per frame (per the polish report).
 */
export function RouteLine({ listening = false }: { listening?: boolean }) {
  const theme = useTheme();
  const reducedMotion = useReducedMotion();
  const compressed = useSharedValue(0);

  useAnimatedReaction(
    () => listening,
    (active) => {
      compressed.value = withTiming(active ? 1 : 0, {
        duration: reducedMotion ? 0 : Motion.voiceCompress,
        easing: Easing.cubicBezier(0.23, 1, 0.32, 1),
      });
    },
    [],
  );

  const endStyle = useAnimatedStyle(() => {
    const c = compressed.value;
    return {
      transform: [{ scaleX: 1 - 0.62 * c }, { scaleY: 1 - 0.86 * c }],
      opacity: active ? 1 : 1,
    };
  });
  const lineStyle = useAnimatedStyle(() => ({
    opacity: reducedMotion ? 1 : 1 - compressed.value,
  }));

  return (
    <View style={styles.container}>
      <Animated.View style={[styles.dot, styles.dotOpen, endStyle]} />
      <Animated.View style={[styles.line, lineStyle]} />
      <Animated.View style={[styles.dot, styles.dotSolid, endStyle]} />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    height: 28,
  },
  dot: {
    width: 10,
    height: 10,
    borderRadius: Radius.full,
  },
  dotOpen: {
    borderWidth: 2,
    borderColor: '#006457',
  },
  dotSolid: {
    backgroundColor: '#006457',
  },
  line: {
    flex: 1,
    height: 2,
    backgroundColor: '#006457',
    borderRadius: Radius.full,
    marginHorizontal: 2,
  },
});
