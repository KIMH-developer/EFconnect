#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")/../mobile"
command -v flutter >/dev/null 2>&1 || { echo 'Flutter SDK is required: https://flutter.dev'; exit 1; }
if [ ! -d android ] || [ ! -d ios ]; then
  flutter create . --platforms=android,ios
fi
flutter pub get
