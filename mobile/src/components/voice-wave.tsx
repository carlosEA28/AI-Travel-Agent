import { View, StyleSheet } from 'react-native';
import Animated, {
  useSharedValue,
  withTiming,
  withRepeat,
  withDelay,
  useAnimatedStyle,
  useAnimatedReaction,
  Easing,
} from 'react-native-reanimated';

import { Colors, Motion, Radius } from '@/constants/theme';
import { useTheme } from '@/hooks/use-theme';
import { useReducedMotion } from '@/hooks/use-reduced-motion';

const BAR_COUNT = 5;
const BAR_WIDTH = 6;
const BAR_GAP = 6;
const BAR_MIN_HEIGHT = 14;
const BAR_MAX_HEIGHT = 30;

/**
 * Voice signature wave.
 *
 * Bars oscillate in scale/opacity only — no SVG path rewrites while recording.
 * With reduced motion the wave stays static; recording is communicated by the
 * label, never by motion alone.
 */
export function VoiceWave({ listening = false }: { listening?: boolean }) {
  const theme = useTheme();
  const reducedMotion = useReducedMotion();
  const scales = Array.from({ length: BAR_COUNT }, () => useSharedValue(1));

  useAnimatedReaction(
    () => listening,
    (active) => {
      if (reducedMotion) {
        scales.forEach((s) => {
          s.value = withTiming(1, { duration: Motion.stateChange });
        });
        return;
      }
      if (!active) {
        scales.forEach((s) => {
          s.value = withTiming(1, { duration: 200 });
        });
        return;
      }
      scales.forEach((s, i) => {
        s.value = withDelay(
          i * 90,
          withRepeat(
            withTiming(0.5 + (i % 2) * 0.45, {
              duration: 520,
              easing: Easing.inOut(Easing.cubicBezier(0.23, 1, 0.32, 1)),
            }),
            -1,
            true,
          ),
        );
      });
    },
    [],
  );

  return (
    <View style={styles.container} accessibilityLabel="Onda de voz" accessible={listening}>
      {scales.map((scale, i) => {
        const style = useAnimatedStyle(() => ({
          height: BAR_MIN_HEIGHT + (BAR_MAX_HEIGHT - BAR_MIN_HEIGHT) * scale.value,
          opacity: 0.55 + 0.45 * scale.value,
          backgroundColor: theme.primary,
        }));
        return <Animated.View key={i} style={[styles.bar, style]} />;
      })}
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: BAR_GAP,
  },
  bar: {
    width: BAR_WIDTH,
    height: BAR_MIN_HEIGHT,
    borderRadius: Radius.full,
  },
});
