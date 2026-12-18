import { SymbolView } from 'expo-symbols';
import { View, StyleSheet } from 'react-native';

import { Colors, Spacing } from '@/constants/theme';
import { useTheme } from '@/hooks/use-theme';

type IconName =
  | 'wave'
  | 'compass'
  | 'bag'
  | 'gear'
  | 'mic'
  | 'up'
  | 'stop'
  | 'plane'
  | 'beach'
  | 'calendar'
  | 'right'
  | 'left'
  | 'arrow'
  | 'plus'
  | 'close'
  | 'filters'
  | 'pin'
  | 'people'
  | 'bookmark'
  | 'pie'
  | 'edit'
  | 'bed'
  | 'food'
  | 'car'
  | 'ticket'
  | 'history'
  | 'check';

const symbolMap: Record<IconName, string> = {
  wave: 'wave',
  compass: 'compass',
  bag: 'bag',
  gear: 'gear',
  mic: 'mic',
  up: 'arrow.up',
  stop: 'stop',
  plane: 'airplane',
  beach: 'beach',
  calendar: 'calendar',
  right: 'chevron.right',
  left: 'chevron.left',
  arrow: 'arrow.right',
  plus: 'plus',
  close: 'xmark',
  filters: 'line.horizontal.3.decrease.circle',
  pin: 'mappin',
  people: 'person.2',
  bookmark: 'bookmark',
  pie: 'chart.pie',
  edit: 'pencil',
  bed: 'bed.double',
  food: 'fork.knife',
  car: 'car',
  ticket: 'ticket',
  history: 'clock',
  check: 'checkmark',
};

interface IconProps {
  name: IconName;
  size?: number;
  color?: string;
  style?: any;
}

export function Icon({ name, size = 24, color, style }: IconProps) {
  const theme = useTheme();
  return (
    <SymbolView
      name={symbolMap[name]}
      size={size}
      tintColor={color ?? theme.primary}
      style={[styles.base, style]}
    />
  );
}

const styles = StyleSheet.create({
  base: {
    marginRight: Spacing.one,
  },
});
