import { Pressable, Text, type TextStyle, type ViewStyle, StyleSheet } from 'react-native';
import Animated, {
  useSharedValue,
  withTiming,
  useAnimatedStyle,
  interpolateColor,
  interpolate,
  Easing,
} from 'react-native-reanimated';

import { Colors, Motion, Radius, Spacing } from '@/constants/theme';
import { useTheme } from '@/hooks/use-theme';
import { useReducedMotion } from '@/hooks/use-reduced-motion';
import { Icon } from '@/components/icon';

type Variant = 'primary' | 'outline' | 'text';

interface ThemedButtonProps {
  variant?: Variant;
  disabled?: boolean;
  onPress?: () => void;
  children: React.ReactNode;
  icon?: keyof typeof import('@/components/icon').symbolMap;
  iconTrailing?: boolean;
  style?: ViewStyle;
  textStyle?: TextStyle;
  size?: 'default' | 'compact';
}

/**
 * Linha Viva button.
 *
 * Press feedback is colour + opacity only — no scale — matching the
 * protótipo's polish decision ("O estado pressionado usa cor e opacidade,
 * sem escala"). 120 ms ease-out, runs on the UI thread via Reanimated so it
 * stays crisp even while the JS thread is busy.
 */
export function ThemedButton({
  variant = 'primary',
  disabled = false,
  onPress,
  children,
  icon,
  iconTrailing = false,
  style,
  textStyle,
  size = 'default',
  ...rest
}: ThemedButtonProps & React.ComponentPropsWithoutRef<typeof Pressable>) {
  const theme = useTheme();
  const reducedMotion = useReducedMotion();
  const pressed = useSharedValue(0);

  const onPressIn = () => {
    if (disabled || reducedMotion) return;
    pressed.value = withTiming(1, {
      duration: Motion.stateChange,
      easing: Easing.cubicBezier(0.23, 1, 0.32, 1),
    });
  };
  const onPressOut = () => {
    if (disabled || reducedMotion) return;
    pressed.value = withTiming(0, {
      duration: Motion.stateChange,
      easing: Easing.cubicBezier(0.23, 1, 0.32, 1),
    });
  };

  const animatedStyle = useAnimatedStyle(() => {
    const p = pressed.value;
    let backgroundColor: string;
    let borderColor: string | undefined;
    let color: string;

    if (variant === 'primary') {
      backgroundColor = disabled ? theme.outline : interpolateColor(p, theme.primary, theme.primarySoft);
      color = theme.onPrimary;
    } else if (variant === 'outline') {
      backgroundColor = interpolateColor(p, 'transparent', theme.primarySoft);
      borderColor = disabled ? theme.outline : theme.primary;
      color = disabled ? theme.onSurfaceMuted : theme.primary;
    } else {
      backgroundColor = 'transparent';
      color = disabled ? theme.onSurfaceMuted : theme.primary;
    }

    return {
      backgroundColor,
      borderColor,
      opacity: disabled ? 0.42 : interpolate(p, [0, 1], [1, 0.84]),
    };
  });

  const baseStyle: ViewStyle = {
    minHeight: size === 'compact' ? 48 : 52,
    borderRadius: Radius.button,
    alignItems: 'center',
    justifyContent: 'center',
    flexDirection: 'row',
    gap: Spacing.one,
    ...(variant === 'outline' ? { borderWidth: 1 } : {}),
  };

  const textColor = variant === 'text' ? theme.primary : 'inherit';

  return (
    <Animated.Pressable
      disabled={disabled}
      onPressIn={onPressIn}
      onPressOut={onPressOut}
      onPress={onPress}
      style={[baseStyle, style, animatedStyle]}
      {...rest}>
      {icon && !iconTrailing && <Icon name={icon} size={18} color={variant === 'text' ? theme.primary : theme.onPrimary} />}
      <Text style={[textStyle, { color: variant === 'text' ? theme.primary : 'inherit', fontWeight: '600' as const }]}>
        {children}
      </Text>
      {icon && iconTrailing && <Icon name={icon} size={18} color={variant === 'text' ? theme.primary : theme.onPrimary} />}
    </Animated.Pressable>
  );
}

const styles = StyleSheet.create({});
