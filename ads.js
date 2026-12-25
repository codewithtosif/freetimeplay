/*
 * Free Time Play – Google AdMob Manager (Capacitor Android)
 *
 * Replace the TEST IDs below with your real AdMob Ad Unit IDs
 * from https://admob.google.com/ and set isTesting: false before
 * publishing to Google Play.
 *
 * Also update ADMOB_APP_ID in GitHub Repository Variables/Secrets
 * so scripts/configure-android.py writes your real App ID into
 * AndroidManifest.xml during CI builds.
 */
(function () {
  'use strict';

  const ADS_CONFIG = {
    isTesting: true, // Set to false when using your live AdMob Unit IDs
    bannerId: 'ca-app-pub-3940256099942544/6300978111',       // Google Test Banner ID
    interstitialId: 'ca-app-pub-3940256099942544/1033173712', // Google Test Interstitial ID
    interstitialEvery: 3,       // Show interstitial every Nth return to menu
    interstitialCooldownMs: 90000 // Minimum 90 seconds between interstitials
  };

  let initialized = false;
  let bannerVisible = false;
  let interstitialReady = false;
  let returnsCount = 0;
  let lastInterstitialAt = 0;

  function getPlugin() {
    try {
      const cap = window.Capacitor;
      if (!cap || typeof cap.isNativePlatform !== 'function' || !cap.isNativePlatform()) {
        return null;
      }
      return cap.Plugins && cap.Plugins.AdMob ? cap.Plugins.AdMob : null;
    } catch (e) {
      return null;
    }
  }

  async function init() {
    const AdMob = getPlugin();
    if (!AdMob || initialized) return false;
    try {
      // Request GDPR / UMP consent info before requesting ads (Play Store requirement)
      try {
        const consent = await AdMob.requestConsentInfo({ debugGeography: 0 });
        if (consent && consent.isConsentFormAvailable && consent.status === 'REQUIRED') {
          await AdMob.showConsentForm();
        }
      } catch (consentErr) {
        // Continue safely if UMP form is not configured yet in AdMob console
      }

      await AdMob.initialize({
        initializeForTesting: ADS_CONFIG.isTesting
      });
      initialized = true;
      preloadInterstitial();
      showBanner();
      return true;
    } catch (e) {
      return false;
    }
  }

  async function showBanner() {
    const AdMob = getPlugin();
    if (!AdMob || !initialized || bannerVisible) return;
    try {
      await AdMob.showBanner({
        adId: ADS_CONFIG.bannerId,
        adSize: 'ADAPTIVE_BANNER',
        position: 'BOTTOM_CENTER',
        margin: 0,
        isTesting: ADS_CONFIG.isTesting
      });
      bannerVisible = true;
      document.body.classList.add('has-ad-banner');
    } catch (e) {
      bannerVisible = false;
    }
  }

  async function hideBanner() {
    const AdMob = getPlugin();
    if (!AdMob || !initialized || !bannerVisible) return;
    try {
      await AdMob.hideBanner();
    } catch (e) {}
    bannerVisible = false;
    document.body.classList.remove('has-ad-banner');
  }

  async function preloadInterstitial() {
    const AdMob = getPlugin();
    if (!AdMob || !initialized || interstitialReady) return;
    try {
      await AdMob.prepareInterstitial({
        adId: ADS_CONFIG.interstitialId,
        isTesting: ADS_CONFIG.isTesting
      });
      interstitialReady = true;
    } catch (e) {
      interstitialReady = false;
    }
  }

  async function onReturnToMenu() {
    returnsCount++;
    const AdMob = getPlugin();
    if (!AdMob || !initialized) return;

    const now = Date.now();
    const shouldShow =
      returnsCount % ADS_CONFIG.interstitialEvery === 0 &&
      now - lastInterstitialAt >= ADS_CONFIG.interstitialCooldownMs;

    if (shouldShow && interstitialReady) {
      try {
        interstitialReady = false;
        lastInterstitialAt = now;
        await AdMob.showInterstitial();
      } catch (e) {}
      preloadInterstitial();
    } else if (!interstitialReady) {
      preloadInterstitial();
    }
    showBanner();
  }

  async function onOpenGame() {
    await hideBanner();
  }

  window.FTPAds = {
    config: ADS_CONFIG,
    init,
    showBanner,
    hideBanner,
    onOpenGame,
    onReturnToMenu
  };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
