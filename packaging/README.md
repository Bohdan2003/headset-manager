# Building the Arena program

## Mac (only for development)

The arena uses Windows. Build on the Mac after an agent change, because the agent signing key is there, or to test the program locally.

```bash
cd server && JAVA_HOME=/opt/homebrew/opt/openjdk@17 uv run python ../packaging/build.py
```

Result: `dist/Arena.app`. Needs uv, Node.js, JDK 17 (`JAVA_HOME`), the Android SDK and adb.
The build updates `packaging/prebuilt/agent.apk`.
The script checks Java and builds the agent first. If this fails, the old `dist/` stays.

The program is not signed with an Apple certificate. On another Mac, the first start is blocked: open System Settings → Privacy & Security and click Open Anyway (macOS 14 and older: right click → Open).

## Windows

The exe can be built only on Windows. Needs uv and Node.js. No Android SDK needed.

1. Copy the project together with `packaging/prebuilt/` (the ready agent, built on the Mac).
2. Run:

   ```bat
   cd server
   uv run python ..\packaging\build.py
   ```

Result: folder `dist\Arena` with `Arena.exe`. Move the whole folder. The script downloads adb for Windows by itself.

For a USB connection to the headset on Windows you may need the Oculus ADB Driver.
On the first start Windows Firewall asks to allow incoming connections. Without it headsets can't connect.

We do not rebuild the agent on Windows: it must be signed with the same key as on the Mac.

## GitHub Actions

Checks on every push: `.github/workflows/ci.yml`. Build: `.github/workflows/release.yml`.

- A `v*` tag (for example `git tag v1.2.0 && git push origin v1.2.0`) builds the Windows program and puts `Arena-windows.zip` in Releases.
- A push to `main` that changes `server/`, `dashboard/`, `agent/` or `packaging/` (not only `.md` files) builds it and makes a **pre-release** `build-N`. These builds passed the automatic checks, but nobody tested them on a headset.
- A manual run (Actions → Build Arena → Run workflow) on `main` also makes a pre-release. On another branch it only builds: the archive is on the run page for 14 days.

The checks from `ci.yml` run first. If they fail, nothing is built.

GitHub machines have no signing key, so the agent is not rebuilt there: it takes `packaging/prebuilt/agent.apk` from the repository (`ARENA_PREBUILT_AGENT=1`). If the agent version in the code changed, first build the program on the Mac and commit the new `packaging/prebuilt/`. Otherwise the build stops with an error.
