import { View, Pressable, StyleSheet, useEffect } from 'react-native';
import Animated, {
  useSharedValue,
  withTiming,
  useAnimatedStyle,
  interpolate,
  Easing,
} from 'react-native-reanimated';

import { Colors, Motion, Radius, Spacing, BottomTabInset } from '@/constants/theme';
import { useTheme } from '@/hooks/use-theme';
import { useReducedMotion } from '@/hooks/use-reduced-motion';

interface BottomSheetProps {
  visible: boolean;
  onClose: () => void;
  children: React.ReactNode;
}

/**
 * Bottom sheet that enters from the bottom (240 ms) and exits (160 ms).
 * Interruptible: re-triggering retargets from the current value.
 * With reduced motion the state is applied directly (no position movement).
 */
export function BottomSheet({ visible, onClose, children }: BottomSheetProps) {
  const theme = useTheme();
  const reducedMotion = useReducedMotion();
  const progress = useSharedValue(visible ? 1 : 0);

  useEffect(() => {
    if (reducedMotion) {
      progress.value = visible ? 1 : 0;
      return;
    }
    progress.value = withTiming(visible ? 1 : 0, {
      duration: visible ? Motion.sheetEnter : Motion.sheetExit,
      easing: visible
        ? Easing.cubicBezier(0.2, 0, 0, 1)
        : Easing.cubicBezier(0.3, 0, 1, 1),
    });
  }, [visible, reducedMotion]);

  const sheetStyle = useAnimatedStyle(() => ({
    transform: [{ translateY: `${(1 - progress.value) * 100}%` }],
    opacity: progress.value,
  }));
  const shadeStyle = useAnimatedStyle(() => ({
    opacity: reducedMotion ? (visible ? 0.5 : 0) : interpolate(progress.value, [0, 1], [0, 0.5]),
  }));

  return (
    <Animated.View style={styles.container} pointerEvents={visible ? 'auto' : 'none'}>
      <Pressable
        onPress={onClose}
        style={[styles.shade, shadeStyle]}
        hitSlop={Spacing.two}
        accessibilityLabel="Fechar painel"
      />
      <Animated.View style={[styles.sheet, sheetStyle]}>
        <Pressable onPress={onClose} style={styles.gripContainer} accessibilityLabel="Fechar painel">
          <View style={styles.grip} />
        </Pressable>
        {children}
        <View style={{ height: BottomTabInset + Spacing.three }} />
      </Animated.View>
    </Animated.View>
  );
}

const styles = StyleSheet.create({
  container: {
    ...StyleSheet.absoluteFillObject,
    justifyContent: 'flex-end',
  },
  shade: {
    ...StyleSheet.absoluteFillObject,
    backgroundColor: 'rgba(18, 47, 43, 0.45)',
  },
  sheet: {
    backgroundColor: '#F5F8F2',
    borderTopLeftRadius: Radius.sheet,
    borderTopRightRadius: Radius.sheet,
    paddingHorizontal: Spacing.page,
    paddingTop: Spacing.xl,
    paddingBottom: Spacing.xl,
    minHeight: 200,
    maxHeight: '85%',
  },
  gripContainer: {
    padding: Spacing.sm,
    alignItems: 'center',
  },
  grip: {
    width: 32,
    height: 5,
    backgroundColor: '#D4DDD6',
    borderRadius: Radius.full,
  },
});
