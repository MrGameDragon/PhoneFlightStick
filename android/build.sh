#!/bin/sh
# Ubuntu: apt install aapt apksigner zipalign dalvik-exchange android-sdk-platform-23 default-jdk-headless
# Usage: KEYSTORE=/path/my.jks sh build.sh   (key alias must be "k")
set -e
cd "$(dirname "$0")"
J=/usr/lib/android-sdk/platforms/android-23/android.jar
mkdir -p build/stub build/obj
javac --release 8 -encoding utf8 -cp $J -d build/stub stub/android/bluetooth/*.java
javac --release 8 -encoding utf8 -cp build/stub:$J -d build/obj src/x/stick/Main.java
dalvik-exchange --dex --output=build/classes.dex build/obj
aapt package -f -M AndroidManifest.xml -S res -A assets -I $J -F build/u.apk
(cd build && aapt add u.apk classes.dex)
zipalign -f 4 build/u.apk build/a.apk
apksigner sign --ks "$KEYSTORE" --out build/xplane-stick.apk build/a.apk
