import 'package:flutter/material.dart';

class Brand {
  static const cyan = Color(0xFF19C8E6);
  static const violet = Color(0xFF8055E8);
  static const navy = Color(0xFF17233F);
  static const white = Color(0xFFFFFFFF);
}

class AppTheme {
  static ThemeData light() => _build(Brightness.light);
  static ThemeData dark() => _build(Brightness.dark);

  static ThemeData _build(Brightness b) {
    final dark = b == Brightness.dark;
    final scheme = ColorScheme(
      brightness: b,
      primary: Brand.cyan,
      onPrimary: Brand.navy,
      secondary: Brand.violet,
      onSecondary: Brand.white,
      error: const Color(0xFFFF3040),
      onError: Brand.white,
      surface: dark ? const Color(0xFF0B0B0E) : Brand.white,
      onSurface: dark ? Brand.white : Brand.navy,
    );
    return ThemeData(
      useMaterial3: true,
      colorScheme: scheme,
      scaffoldBackgroundColor: scheme.surface,
      navigationBarTheme: NavigationBarThemeData(
        backgroundColor: scheme.surface,
        indicatorColor: Brand.cyan.withValues(alpha: 0.2),
      ),
    );
  }
}
