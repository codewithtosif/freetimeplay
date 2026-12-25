# Google Play Store & AdMob Setup Guide

Yeh repo ab **20 English games**, **Google AdMob integration**, **Privacy Policy**, aur **GitHub Actions APK + AAB release builds** (zero Actions artifact storage use!) ke saath ready hai.

## 1. GitHub Artifact Storage Full Issue — Already Fixed!
- `.github/workflows/build-apk.yml` se `actions/upload-artifact` **hata diya gaya hai**.
- Ab **`FreeTimePlay.apk`** aur **`FreeTimePlay.aab`** seedha **GitHub Releases** mein publish honge (jo Actions artifact quota mein count nahi hota!).
- Purane saved artifact (`FreeTimePlay`, ~3.23 MB) ko agar delete karna ho to GitHub → **Actions** → purana workflow run → **Artifacts** → delete icon click karo.

## 2. Live AdMob Ads Lagane Ka Tarika
Abhi app mein **Google Official Test Ad IDs** lage hain (testing ke liye safe hain). Play Store publish karne se pehle apne real AdMob IDs daalo:

1. [Google AdMob](https://admob.google.com/) mein apna Android app add karo (`com.freetimeplay.games`).
2. 1 **Banner Ad Unit** aur 1 **Interstitial Ad Unit** banao.
3. [`ads.js`](./ads.js) mein ye 3 values update karo:
   - `isTesting: false`
   - `bannerId: 'ca-app-pub-XXXX/XXXX'`
   - `interstitialId: 'ca-app-pub-XXXX/XXXX'`
4. GitHub Repo → **Settings → Secrets and variables → Actions → New repository secret**:
   - Name: `ADMOB_APP_ID`
   - Value: `ca-app-pub-XXXX~XXXX` (aapka real AdMob App ID, `~` wala)

> Ads automatic behavior:
> - Menu screen par neeche **Adaptive Banner** dikhega (padding added so koi button cover nahi hoga).
> - Game khelte waqt banner hide ho jayega (clean gameplay, accidental clicks se bachaav).
> - Har 3rd game se menu par wapas aane par (min 90s gap) ek **Interstitial Ad** dikhega.
> - Normal web browser mein ads safely skip ho jaate hain.

## 3. Release Keystore Banana & Play Store Signed AAB/APK
Apne computer par terminal mein ek baar ye command chalao (strong password rakhna aur `.keystore` file backup rakhna!):

```bash
keytool -genkey -v -keystore release.keystore -alias freetimeplay -keyalg RSA -keysize 2048 -validity 10000
base64 -w 0 release.keystore > keystore.b64.txt
```

Ab GitHub Repo → **Settings → Secrets and variables → Actions** mein ye 4 secrets add karo:
- `ANDROID_KEYSTORE_BASE64` → `keystore.b64.txt` ka poora content
- `KEYSTORE_PASSWORD` → keystore ka password
- `KEY_ALIAS` → `freetimeplay`
- `KEY_PASSWORD` → key password

Jab ye 4 secrets add ho jayenge, agla push / manual workflow run **signed `FreeTimePlay.apk`** aur **Play Store ready signed `FreeTimePlay.aab`** (Android 16 / **API level 36**) generate karke **GitHub Releases** mein daal dega!

> **Important:** `release.keystore` aur `keystore.b64.txt` ko kabhi GitHub repo mein commit mat karna!

## 4. Play Store Listing Checklist
- **Privacy Policy URL:** GitHub Repo → **Settings → Pages** → Deploy from `main` branch (`/root`), phir URL hoga:
  `https://codewithtosif.github.io/freetimeplay/privacy-policy.html`
- **Target API Level:** Already configured for **Android 16 (API 36)** via Capacitor 8 (Google Play's requirement since Aug 31, 2026).
- **App Icon:** `icon-512.png` (512×512 PNG).
- **Data Safety form in Play Console:** Declare Advertising ID, Approximate Location, Device IDs, and Ad Interactions (collected by Google AdMob SDK).
- **Ads declaration:** Select **"Yes, my app contains ads"**.
- **Feature Graphic (1024×500) & Screenshots:** Play Console upload ke liye 2–8 mobile screenshots aur 1024×500 banner add kar lena.
