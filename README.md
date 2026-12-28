# HyperSurf RU/EN for Xiaomi Watch (VelaOS)

A Russian/English localization of [HyperSurf](https://github.com/AetherZeng1145/HyperSurf), prepared for VelaOS smartwatches.

## Current status

- Source revision: **0.3.8**.
- Russian is the default interface language.
- The interface language is changed in **Settings → Language**.
- Russian and English keyboard layouts are included.
- This repository builds a VelaOS `.rpk` package with GitHub Actions.

This is a community localization. The original project and its upstream attribution remain credited to AetherZeng1145. See [LICENSE](https://github.com/AetherZeng1145/HyperSurf/blob/main/LICENSE).

## Upload the source archive

Upload the prepared project archive to the repository root using **Add file → Upload files**. The build workflow expects one `.zip` archive in the root. The archive should contain the `HyperSurf-main/` project folder with `package.json`, `package-lock.json`, `src/`, and `tests/`.

## Build

Open **Actions → Build HyperSurf RU EN → Run workflow**. The workflow:

1. Extracts the source archive.
2. Installs the locked dependencies with `npm ci`.
3. Runs localization regression tests.
4. Builds and verifies that a non-empty `.rpk` file exists.
5. Uploads the RPK as an Actions artifact and publishes it as a GitHub pre-release.

A successful workflow is required before treating the watch package as ready.

## Install on the watch

Download the `.rpk` file from the latest GitHub Release and transfer it to your phone. Install it through the Vela app installation method supported by your watch/phone setup (for this project: Mi Fitness → Third-party apps → Install from file).

## Limitations

The source checks do not replace testing on a physical watch. Website compatibility, Tecko rendering, network requests, and on-device interaction must still be verified on the target device.
