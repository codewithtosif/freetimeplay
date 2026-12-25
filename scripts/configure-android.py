#!/usr/bin/env python3
"""
Patches generated Capacitor Android project for Google Play Store & AdMob:
- Sets targetSdkVersion / compileSdkVersion to 36 (Android 16) if lower
- Sets versionCode & versionName from env (APP_VERSION_CODE / APP_VERSION_NAME)
- Adds INTERNET, ACCESS_NETWORK_STATE, and AD_ID permissions + AdMob APPLICATION_ID meta-data
- Enables release signing in android/app/build.gradle when signing env vars are present
"""
import os
import re
import sys

TEST_ADMOB_APP_ID = "ca-app-pub-3940256099942544~3347511713"
admob_app_id = os.environ.get("ADMOB_APP_ID", "").strip() or TEST_ADMOB_APP_ID
version_code = os.environ.get("APP_VERSION_CODE", "1").strip() or "1"
version_name = os.environ.get("APP_VERSION_NAME", "1.0.0").strip() or "1.0.0"

# 1. Ensure compileSdkVersion and targetSdkVersion >= 36 (Google Play requirement)
vars_path = "android/variables.gradle"
if os.path.exists(vars_path):
    txt = open(vars_path, encoding="utf-8").read()
    for key in ("compileSdkVersion", "targetSdkVersion"):
        m = re.search(rf"{key}\s*=\s*(\d+)", txt)
        if m and int(m.group(1)) < 36:
            txt = re.sub(rf"{key}\s*=\s*\d+", f"{key} = 36", txt)
    open(vars_path, "w", encoding="utf-8").write(txt)
    print(f"Patched {vars_path} (ensured SDK >= 36)")

# 2. Patch AndroidManifest.xml with permissions & AdMob APPLICATION_ID
manifest_path = "android/app/src/main/AndroidManifest.xml"
if os.path.exists(manifest_path):
    mtxt = open(manifest_path, encoding="utf-8").read()
    perms = [
        "android.permission.INTERNET",
        "android.permission.ACCESS_NETWORK_STATE",
        "com.google.android.gms.permission.AD_ID",
    ]
    for p in perms:
        if p not in mtxt:
            mtxt = mtxt.replace(
                "</manifest>",
                f'    <uses-permission android:name="{p}" />\n</manifest>',
                1,
            )
    meta_name = "com.google.android.gms.ads.APPLICATION_ID"
    meta_tag = (
        f'        <meta-data\n'
        f'            android:name="{meta_name}"\n'
        f'            android:value="{admob_app_id}" />'
    )
    if meta_name in mtxt:
        mtxt = re.sub(
            r'<meta-data[^>]*android:name="com\.google\.android\.gms\.ads\.APPLICATION_ID"[^>]*/>',
            meta_tag,
            mtxt,
        )
    else:
        mtxt = mtxt.replace("</application>", f"{meta_tag}\n    </application>", 1)
    open(manifest_path, "w", encoding="utf-8").write(mtxt)
    using_test = admob_app_id == TEST_ADMOB_APP_ID
    print(f"Patched {manifest_path} (AdMob App ID: {'TEST' if using_test else 'LIVE'})")
else:
    print(f"ERROR: {manifest_path} not found!", file=sys.stderr)
    sys.exit(1)

# 3. Patch android/app/build.gradle for versionCode, versionName, and optional release signing
gradle_path = "android/app/build.gradle"
if os.path.exists(gradle_path):
    gtxt = open(gradle_path, encoding="utf-8").read()
    gtxt = re.sub(r"versionCode\s+\d+", f"versionCode {version_code}", gtxt, count=1)
    gtxt = re.sub(r'versionName\s+"[^"]*"', f'versionName "{version_name}"', gtxt, count=1)

    ks_path = os.environ.get("KEYSTORE_FILE", "").strip()
    ks_pass = os.environ.get("KEYSTORE_PASSWORD", "").strip()
    key_alias = os.environ.get("KEY_ALIAS", "").strip()
    key_pass = os.environ.get("KEY_PASSWORD", "").strip()

    if ks_path and ks_pass and key_alias and key_pass and "signingConfigs {" not in gtxt:
        ks_abs = os.path.abspath(ks_path).replace("\\", "/")
        signing_block = f"""    signingConfigs {{
        release {{
            storeFile file("{ks_abs}")
            storePassword System.getenv("KEYSTORE_PASSWORD")
            keyAlias System.getenv("KEY_ALIAS")
            keyPassword System.getenv("KEY_PASSWORD")
        }}
    }}
"""
        gtxt = gtxt.replace("    buildTypes {", signing_block + "    buildTypes {", 1)
        gtxt = re.sub(
            r"(buildTypes\s*\{[\s\S]*?release\s*\{)",
            r"\1\n            signingConfig signingConfigs.release",
            gtxt,
            count=1,
        )
        print("Configured release signing in build.gradle")
    else:
        print("No keystore env vars detected; building without release signing config")

    open(gradle_path, "w", encoding="utf-8").write(gtxt)
    print(f"Patched {gradle_path} (versionCode={version_code}, versionName={version_name})")
else:
    print(f"ERROR: {gradle_path} not found!", file=sys.stderr)
    sys.exit(1)
