#!/usr/bin/env bash
# Checks that this folder is a valid repository root for the iOS workflow:
# every path the workflow references must exist right here.
# Usage:  bash tools/check-layout.sh      (run from the mobile/ folder)
set -u

fail=0
check() { if [ -e "$1" ]; then echo "ok      $1"; else echo "MISSING $1"; fail=1; fi; }

echo "Repository root: $(pwd)"
echo

# what npm ci and setup-node's npm cache need
check package.json
check package-lock.json
# what npx cap copy ios writes into
check capacitor.config.json
check www/index.html
# what CocoaPods and xcodebuild need
check ios/App/Podfile
check ios/App/App.xcworkspace
check ios/App/App.xcodeproj/project.pbxproj
check ios/App/App/Info.plist
# the workflow itself must sit at the repo root, not one level down
check .github/workflows/build-ios-ipa.yml

echo
if [ -e mobile ]; then
  echo "WARNING: there is a nested 'mobile' folder here, so this is probably the archive"
  echo "         root and not the repository root. Upload the CONTENTS of mobile/ instead."
fi

if [ "$fail" -ne 0 ]; then
  echo
  echo "Layout is NOT ready: upload the contents of the mobile folder as the repo root."
  exit 1
fi

echo "Layout looks right for the workflow."
