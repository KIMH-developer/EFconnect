import 'package:flutter_test/flutter_test.dart';
import 'package:efconnect/app.dart';

void main() {
  testWidgets('shows the five primary navigation tabs', (tester) async {
    await tester.pumpWidget(const EFConnectApp());
    expect(find.text('Home'), findsOneWidget);
    expect(find.text('Reels'), findsOneWidget);
    expect(find.text('Messages'), findsOneWidget);
    expect(find.text('Explore'), findsOneWidget);
    expect(find.text('Profile'), findsOneWidget);
  });
}
