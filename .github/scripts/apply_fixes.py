#!/usr/bin/env python3
"""Apply the HyperSurf RU/EN 0.3.8 watch fixes to an extracted source tree."""
from pathlib import Path
import sys

root = Path(sys.argv[1]).resolve()

def edit(rel, transform, label):
    path = root / rel
    source = path.read_text(encoding="utf-8")
    updated = transform(source)
    if updated == source:
        raise SystemExit(f"No change made for {label}; the expected source block was not found or the fix is already applied.")
    path.write_text(updated, encoding="utf-8")
    print(f"Applied: {label}")

# Fix four malformed Vela UX show expressions in the original keyboard component.
def fix_keyboard(s):
    replacements = [
        ('show="{{&& !numFlag}}"', 'show="{{!numFlag}}"', 1),
        ('show="{{&&!numFlag && lang !== \'ru\'}}"', 'show="{{!numFlag && lang !== \'ru\'}}"', 3),
    ]
    for broken, corrected, expected in replacements:
        count = s.count(broken)
        if count != expected:
            raise SystemExit(f"Keyboard compatibility patch expected {expected} instance(s), found {count}.")
        s = s.replace(broken, corrected)
    return s
edit("src/components/InputMethod/InputMethod.ux", fix_keyboard, "keyboard template compatibility")

# Receive router.push({params:{searchText}}) as a Vela protected page property.
def fix_browser(s):
    old = """  export default {
    data: {
      searchText: '',
      pageTitle: '',
      results: [],
      loading: true,
      historyStack: [],
      isReadingMode: false,
      titleTimer: null,
      scrollPosition: 0,
      needsScrolling: false,
      lang: 'ru'
    },"""
    new = """  export default {
    // Vela Quick App route parameters must be declared in protected.
    // Page state lives here too because protected cannot coexist with data.
    protected: {
      searchText: '',
      pageTitle: '',
      results: [],
      loading: true,
      historyStack: [],
      isReadingMode: false,
      titleTimer: null,
      scrollPosition: 0,
      needsScrolling: false,
      lang: 'ru'
    },"""
    if old not in s:
        raise SystemExit("Browser page model does not match expected v0.3.6 source.")
    return s.replace(old, new, 1)
edit("src/pages/browser/browser.ux", fix_browser, "search query route parameter")

# Start at the home page and send only first-time users to the welcome flow.
def fix_home(s):
    import_tag = '<import name="comp-input-method" src="../../components/InputMethod/InputMethod.ux"></import>\\n\\n'
    if '<import name="comp-input-method"' in s:
        raise SystemExit("InputMethod import already exists; refusing to apply this patch twice.")
    if not s.startswith("<template>"):
        raise SystemExit("Home page template does not start with the expected root tag.")
    s = import_tag + s
    old_tpl = """<template>
  <div class="page-container">"""
    new_tpl = """<template>
  <div class="page-root">
    <div class="startup-check" if="{{isCheckingWelcome}}"></div>
    <div class="page-container" if="{{!isCheckingWelcome}}">"""
    if old_tpl not in s:
        raise SystemExit("Home page template does not match expected v0.3.6 source.")
    s = s.replace(old_tpl, new_tpl, 1)
    old_style = """<style>
  .page-container {"""
    new_style = """<style>
  .page-root {
    width: 466px;
    height: 466px;
    background-color: #080D18;
  }
  .startup-check {
    width: 466px;
    height: 466px;
    background-color: #080D18;
  }
  .page-container {"""
    if old_style not in s:
        raise SystemExit("Home page style anchor not found.")
    s = s.replace(old_style, new_style, 1)
    old_close = """    ></comp-input-method>
  </div>
</template>"""
    new_close = """    ></comp-input-method>
    </div>
  </div>
</template>"""
    if old_close not in s:
        raise SystemExit("Home page closing template block not found.")
    s = s.replace(old_close, new_close, 1)
    old_logic = """    data: {
      isKeyboardHidden: true,
      searchText: "",
      lang: 'ru'
    },
    onInit() { this.loadLanguage(); },
    onShow() { this.loadLanguage(); },"""
    new_logic = """    data: {
      isKeyboardHidden: true,
      isCheckingWelcome: true,
      searchText: "",
      lang: 'ru'
    },
    onInit() {
      this.loadLanguage();
      this.checkWelcomeStatus();
    },
    onShow() { this.loadLanguage(); },
    checkWelcomeStatus() {
      storage.get({
        key: 'welcome_completed',
        success: (value) => {
          if (value === '1') {
            this.isCheckingWelcome = false;
          } else {
            router.replace({ uri: 'pages/welcome' });
          }
        },
        fail: () => {
          router.replace({ uri: 'pages/welcome' });
        }
      });
    },"""
    if old_logic not in s:
        raise SystemExit("Home page lifecycle block does not match expected v0.3.6 source.")
    return s.replace(old_logic, new_logic, 1)
edit("src/pages/homeindex/homeindex.ux", fix_home, "one-time welcome gate")

# Avoid returning from the Zendes agreement to the welcome screen unconditionally.
def fix_protocol(s):
    old = """  goBack() {
    router.back({
      uri: 'pages/welcome'
    });
  }"""
    new = """  goBack() {
    router.back();
  }"""
    if old not in s:
        raise SystemExit("Zendes protocol back handler was not found.")
    return s.replace(old, new, 1)
edit("src/pages/protocol/zendes/zendes.ux", fix_protocol, "protocol back navigation")

# Make homeindex the app entry; it performs the first-run check before displaying content.
def fix_manifest(s):
    if '"entry": "pages/welcome"' not in s:
        raise SystemExit("Manifest entry point was not the expected welcome page.")
    s = s.replace('"versionName": "0.3.6"', '"versionName": "0.3.8"', 1)
    s = s.replace('"versionCode": 9', '"versionCode": 11', 1)
    return s.replace('"entry": "pages/welcome"', '"entry": "pages/homeindex"', 1)
edit("src/manifest.json", fix_manifest, "app entry and version metadata")

# Update package metadata and the About screen to 0.3.7.
def bump_package(s):
    if '"version": "0.3.6"' not in s:
        raise SystemExit("Package version was not 0.3.6.")
    return s.replace('"version": "0.3.6"', '"version": "0.3.8"', 1)
edit("package.json", bump_package, "package version")

def bump_lock(s):
    if s.count('"version": "0.3.6"') < 2:
        raise SystemExit("Expected root package version entries in package-lock.json.")
    # Update only the lockfile root and packages[""] entries. A nested tool
    # package may independently have version 0.3.6 and must remain untouched.
    return s.replace('"version": "0.3.6"', '"version": "0.3.8"', 2)
edit("package-lock.json", bump_lock, "lockfile version")

def bump_about(s):
    if "Version 0.3.6" not in s or "Версия 0.3.6" not in s:
        raise SystemExit("About page version labels were not found.")
    return s.replace("Version 0.3.6", "Version 0.3.8").replace("Версия 0.3.6", "Версия 0.3.8")
edit("src/pages/settings/about/about.ux", bump_about, "About screen version")

# Regression checks now assert the new route and first-run behavior.
def fix_tests(s):
    s = s.replace("manifest.versionName, '0.3.6'", "manifest.versionName, '0.3.8'")
    s = s.replace("manifest.versionCode, 9", "manifest.versionCode, 11")
    s = s.replace("read('package.json')).version, '0.3.6'", "read('package.json')).version, '0.3.8'")
    s = s.replace("read('package-lock.json')).version, '0.3.6'", "read('package-lock.json')).version, '0.3.8'")
    s = s.replace("assert.strictEqual(manifest.versionCode, 11);", "assert.strictEqual(manifest.versionCode, 11);\nassert.strictEqual(manifest.router.entry, 'pages/homeindex');", 1)
    s = s.replace("assert.ok(home.includes('settings-button'));", "assert.ok(home.includes('settings-button'));\nassert.ok(home.includes('<import name=\\\"comp-input-method\\\"'));\nassert.ok(home.includes('isCheckingWelcome'));\nassert.ok(home.includes(\"key: 'welcome_completed'\"));", 1)
    s = s.replace("assert.ok(browser.includes('parseGoogleMobile'));", "assert.ok(browser.includes('parseGoogleMobile'));\nassert.ok(browser.includes('protected: {'));\nassert.ok(browser.includes(\"searchText: ''\"));", 1)
    s = s.replace("Версия 0.3.6", "Версия 0.3.8").replace("Version 0.3.6", "Version 0.3.8")
    return s
edit("tests/localization.test.js", fix_tests, "regression tests")

print("HyperSurf RU/EN 0.3.8 source fixes applied.")
