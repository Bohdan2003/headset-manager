# Arena: developer guide

Start here if you are new to the code. This guide explains how the whole system works and links to the exact reference files.
How operators use it: [user guide](user-guide.md). How to install it at an arena: [install guide](install-guide.md).

If this guide and the code disagree, the code wins. Please fix the guide.

## 1. The system

Arena manages Meta Quest headsets in a local network. There are three programs:

```mermaid
flowchart LR
    B["Browser<br/>dashboard, React"]
    subgraph PC["Arena computer"]
        S["server, port 8000<br/>Python, FastAPI"]
        DB[("SQLite")]
        S --- DB
    end
    subgraph Q["Every headset"]
        A["agent<br/>Kotlin app"]
        ADBD["adbd<br/>Android system service"]
        G["Games"]
        A -->|"level B: launch"| G
        A -->|"level C: local ADB, 127.0.0.1"| ADBD
        ADBD -->|"close, restart"| G
    end
    B <-->|"REST /api, WS /live"| S
    S <-->|"WS /agent, Wi-Fi"| A
```

- **server** knows which headsets are online, sends commands, and writes history.
- **dashboard** is a static React app. The server gives its files to the browser.
- **agent** opens the connection to the server. The server never connects to a headset.

**Terms.** *ADB* is Android's tool for commands from a computer. *adbd* is the part of it that runs inside the headset. Commands that go through adbd run as the `shell` user, which may do much more than a normal app. For example, it can close another app.

### Two levels of commands

| Level | Rights | Commands |
|---|---|---|
| **B** | Normal app permissions | `launch`, `show_menu`, `guard`, `set_sleep`, `request_access` |
| **C** | `shell` rights through adbd inside the headset | `close_game`, `restart_game`, `reboot`, `sleep`, `power_off`, `update_agent` |

B must work without C ([ADR-0005](../adr/0005-two-levels-b-and-c.md)). Without ADB the headset stays online, and level C commands return `no_adb`.

### Decisions you must not break

| Rule | Why |
|---|---|
| The server sends command names, never shell text | A stolen server must not be able to run anything it wants ([ADR-0006](../adr/0006-named-commands.md)) |
| The server never controls headsets over ADB and stores no ADB keys | [ADR-0004](../adr/0004-no-adb-from-server.md), [ADR-0007](../adr/0007-no-adb-keys-on-server.md). Only the setup tool uses `adb`, for setup by cable |
| One uvicorn process, no `--workers` | Online headsets and sockets live in memory ([ADR-0011](../adr/0011-python-fastapi-one-process.md)) |
| `protocol.py` is the source of truth | Dashboard types are generated from it ([ADR-0013](../adr/0013-pydantic-source-of-truth.md)) |
| A package name must match `^[a-zA-Z0-9_.]+$` | It goes into a shell command. Server and agent both check it |

All decisions: [ADR index](../adr/README.md).

## 2. Run it on your computer

You need [uv](https://docs.astral.sh/uv/), Node.js 24 (the CI version) and, for the agent, JDK 17 and the Android SDK. uv installs the right Python by itself.

### Without a headset

Terminal 1, the server. A separate database keeps fake headsets away from real ones:

```bash
cd server
HM_ADMIN_TOKEN=dev-admin HM_DATABASE_URL=sqlite+aiosqlite:///./dev.db uv run headset-server
```

Terminal 2, three fake headsets:

```bash
cd server
HM_ADMIN_TOKEN=dev-admin uv run python tools/fake_agent.py --count 3
```

Terminal 3, the dashboard with hot reload:

```bash
cd dashboard
npm install
npm run dev
```

Open http://localhost:5173 and create a password. Vite sends `/api` and `/live` to port 8000.

The token must be the same in terminals 1 and 2. The fake agent uses it to register its headsets.

### Server and built dashboard together

```bash
./scripts/start.sh
```

This builds the dashboard if needed and starts the server on http://localhost:8000. The first time, it writes a random `HM_ADMIN_TOKEN` to `server/.env`. It uses `server/headsets.db`.

### Agent

```bash
cd agent
JAVA_HOME=/opt/homebrew/opt/openjdk@17 ./gradlew assembleDebug
```

Result: `agent/app/build/outputs/apk/debug/app-debug.apk`. The path in `JAVA_HOME` is for Homebrew on a Mac. Gradle 8.10 does not work with very new Java versions.

### Settings

All settings are `HM_*` variables or lines in `server/.env`. Full list: `server/src/headset_server/config.py`.

| Variable | Default | Meaning |
|---|---|---|
| `HM_ADMIN_TOKEN` | none, required | Token for registering headsets |
| `HM_DATABASE_URL` | `sqlite+aiosqlite:///./headsets.db` | Database |
| `HM_PORT` | `8000` | Port |
| `HM_HEARTBEAT_INTERVAL_S` | `5` | How often the agent reports |
| `HM_OFFLINE_AFTER_S` | `15` | Silence before a headset is offline |
| `HM_SESSION_GRACE_S` | `60` | Time to return to a game in the same session |

## 3. How it works

### Connection and live state

```mermaid
sequenceDiagram
    participant A as Agent
    participant S as Server
    participant D as Dashboard
    D->>S: open WS /live (login cookie)
    S-->>D: snapshot (all headsets, last commands)
    A->>S: open WS /agent
    A->>S: hello (headsetId, token, version)
    alt token is wrong
        S-->>A: close with code 4401
    else token is right
        S-->>A: welcome (heartbeat interval)
        S-->>D: headset is online
        A->>S: apps (installed apps)
        loop every 5 s
            A->>S: heartbeat (battery, game, adb, screen)
            S-->>D: headset (new state)
        end
    end
    Note over S: no message for 15 s means offline
```

The current state lives in memory (`registry.py`). A snapshot goes to SQLite every 10 seconds, events go there at once. After a server restart every headset is offline until its agent connects again. The agent retries by itself, with growing pauses of up to 30 seconds.

### A command, from click to result

```mermaid
sequenceDiagram
    participant D as Dashboard
    participant S as Server
    participant A as Agent
    participant H as adbd in the headset
    D->>S: POST /api/commands (headsetIds, cmd, params)
    S->>S: check params
    alt headset is offline or asleep
        S-->>D: failed (offline or asleep)
    else headset is reachable
        S-->>D: sent
        S->>A: command (id, cmd, params, ttlS)
        opt level C command
            A->>H: prepared shell command
            H-->>A: output
        end
        A-->>S: ack (id, ok, reason)
        S-->>D: acked or failed, through WS /live
    end
    Note over S: no ack after ttl + 5 s means timeout
```

- The server creates one command per headset, so results are independent.
- There is no queue for offline headsets. A game must not start by surprise half an hour later ([ADR-0015](../adr/0015-commands-live-10s.md)).
- For `reboot` and `power_off` the agent sends `ack` first, because it can't send it afterwards.

### Local ADB after every boot

```mermaid
stateDiagram-v2
    [*] --> no_wifi
    no_wifi --> waiting_confirmation: Wi-Fi is up, agent turns on wireless debugging
    waiting_confirmation --> connecting: operator taps Always allow on this network
    connecting --> ready: port found with mDNS, TLS login is OK
    connecting --> key_rejected: headset does not know the key
    ready --> no_wifi: Wi-Fi is lost
    key_rejected --> [*]: set up again by cable
```

This is the main path, not every possible change. Other statuses are `key_missing` (setup gave no key) and `error`.

- Quest forgets the confirmation after a reboot. This is why operators must tap it every time.
- If only Wi-Fi drops, the agent recovers without a new tap.
- The port is new every time. The agent finds it through mDNS (a way to find services in a local network).

Details: [adb-access.md](../architecture/features/adb-access.md).

### Setting up a headset by cable

```mermaid
sequenceDiagram
    participant O as Operator
    participant S as Setup tab and server
    participant H as Headset
    O->>S: Install, label
    S->>H: adb install, permissions, Accessibility service
    S->>H: read serial number
    S->>S: register headset, make a token
    S->>H: server address, headsetId, token
    S->>S: make a new ADB key just for this headset
    S->>H: connect with the new key
    H-->>O: Allow USB debugging?
    O->>H: tick Always allow from this computer
    S->>H: check that the key was saved for ever
    S->>H: give the key to the agent
    S->>S: delete the key, put the computer key back
```

After this the headset can log in to its own adbd. The server keeps only a hash of the token.

The same steps exist in two places: `server/src/headset_server/setup_tools.py` and `scripts/provision.sh`. Change both ([T-009](../tasks/T-009-one-setup-implementation.md)).

**The server address is fixed at setup.** Reserve the computer's IP address in the router. If it changes, headsets can't find the server.

Details: [provisioning.md](../architecture/features/provisioning.md).

### Protection

```mermaid
flowchart TD
    OFF["Protection is off"] -->|"guard, or launch with protection"| ON["Protection is active"]
    ON --> E{"What happens?"}
    E -->|"player leaves the game"| R["Agent opens the game again"]
    E -->|"short power press"| W["Agent wakes the headset and restarts the game (needs ADB)"]
    E -->|"no server for 30 s"| P["Protection is paused until the server is back"]
    E -->|"close_game, show_menu, guard off"| X["Protection turns off"]
    R --> ON
    W --> ON
    P --> ON
```

Protection is on the headset, in `Guard` (`Device.kt`). It uses the Accessibility service to notice which app is in front. We can't block the Meta button, so the agent notices the exit and brings the player back.

Details: [protection.md](../architecture/features/protection.md), [power.md](../architecture/features/power.md).

### Sessions and statistics

`sessions.py` makes sessions from heartbeats. A session starts when a game is in front. A return within 60 seconds continues it. Every session has an end reason, such as `exited`, `switched`, `closed`, `restarted`, `power_button` or `offline`. `stats.py` counts the numbers for `GET /api/stats`.

Details: [stats.md](../architecture/features/stats.md).

### Agent update over Wi-Fi

```mermaid
sequenceDiagram
    participant O as Setup tab
    participant S as Server
    participant A as Agent
    participant H as adbd in the headset
    O->>S: POST /api/setup/update-wifi
    S->>A: update_agent (versionCode, sha256, path)
    A->>S: GET /api/agent/apk
    S-->>A: APK file
    A->>A: check SHA-256
    A->>H: copy to /data/local/tmp
    A-->>S: ack
    A->>H: pm install -r
    Note over A: Android stops the old agent, the new one starts
    A->>S: hello (new version)
```

Android accepts only an APK signed with the same key and not older than the installed one. Details: [wifi-update.md](../architecture/features/wifi-update.md).

## 4. Data and security

| Data | Where |
|---|---|
| Online state, open sockets, waiting commands | Server memory |
| Headsets, token hashes, commands, events, sessions | SQLite |
| Dashboard password (scrypt hash) | `auth.json` |
| ADB private key | Only inside the agent on its headset |

The Arena program keeps its files in `%APPDATA%\Arena` (on a developer's Mac: `~/Library/Application Support/Arena`). **Never delete the database:** without the token hashes no headset can connect.

| Entry point | Who may use it |
|---|---|
| `/api/*`, `WS /live` | Signed-in dashboard (cookie, 30 days) |
| `POST /api/headsets` | Admin token (`provision.sh`) |
| `WS /agent` | A headset with its own token |
| `/api/setup/*` | Signed in **and** on the server computer |
| `/health`, `/api/auth/*`, `/api/agent/apk` | Open |

The server uses plain HTTP, so passwords and tokens are not encrypted on the way. Run it only in a trusted local network, never on the open internet.

Message fields, commands and tables: [protocol.md](../architecture/protocol.md). All REST endpoints: http://localhost:8000/docs while the server runs.

## 5. Where to change what

| Task | Start here |
|---|---|
| Message or command format | `server/src/headset_server/protocol.py` |
| Command status, timeouts | `server/src/headset_server/commands.py` |
| Online state, events | `server/src/headset_server/registry.py` |
| Sessions, statistics | `sessions.py`, `stats.py` in the same folder |
| Database tables | `db.py`, then an Alembic migration |
| Headset card | `dashboard/src/components/HeadsetCard.tsx` |
| Command buttons | `dashboard/src/components/ActionBar.tsx` |
| Texts for statuses and errors | `dashboard/src/lib/format.ts` |
| What a command does in the headset | `agent/app/src/main/java/com/arena/agent/Commands.kt` |
| Protection, sleep, current game | `Device.kt` in the same folder |
| Local ADB | `AdbManager.kt`, `LocalAdb.kt`, `MdnsFinder.kt` in the same folder |

### Change the protocol

Always in this order:

```mermaid
flowchart LR
    A["protocol.py"] --> B["server logic and tests"]
    B --> C["npm run gen:types"]
    C --> D["dashboard"]
    C --> E["agent: copy the JSON by hand"]
    D --> F["protocol.md"]
    E --> F
```

`npm run gen:types` (in `dashboard/`) also exports the schemas from the server. Never edit `*.gen.ts` by hand. Kotlin has no generated types, so the compiler does not notice a wrong field name there. Check it yourself.

Full steps for a new command: [add-command](../../.claude/skills/add-command/SKILL.md).

### Change the database

```bash
cd server
uv run alembic revision --autogenerate -m "what changed"
```

Read the new file before you commit it. Migrations run when the server starts.

## 6. Checks

| Part | Commands |
|---|---|
| server | `uv run pytest` |
| dashboard | `npm run lint` and `npm run build` |
| protocol types | `npm run gen:types`, then no changes in git |
| agent | `./gradlew assembleDebug` (it only compiles, there are no agent tests) |

GitHub runs the same checks on every push, see [CI/CD](#7-cicd). It has no headset, so behavior on a device is always checked by hand and written to [quest-checks.md](../research/quest-checks.md).

### Working with a real headset

- Test on headset **203**. Never touch headset **207**.
- **Never run `am force-stop com.arena.agent`.** Android turns off its Accessibility service and does not start it again.
- To update by cable, use `adb install -r`. The agent restarts by itself.
- Raise `versionCode` and `versionName` in `agent/app/build.gradle.kts` for every agent version that goes to headsets.
- After a Meta firmware update, first run the [firmware checklist](../research/firmware-checklist.md).

All rules: [CLAUDE.md](../../CLAUDE.md).

## 7. CI/CD

**CI** (continuous integration) checks every push. **CD** (continuous delivery) builds the program and puts it in [Releases](https://github.com/Bohdan2003/headset-manager/releases). Both run in GitHub Actions. The last step, installing at the arena, is done by hand.

```mermaid
flowchart TD
    A["Push to a branch"] --> B["CI: checks"]
    B --> C["Pull request, merge to main"]
    C --> D{"Did the program change?"}
    D -->|"No, only docs"| E["Only CI runs, no build"]
    D -->|Yes| F["Build Arena: the same checks again"]
    T["Push a v* tag"] --> F
    F -->|"checks failed"| X["Stop: no build, no release"]
    F -->|"checks passed"| G["Build on Windows"]
    G --> H["Releases: Arena-windows.zip"]
    H --> I["By hand: install at the arena"]
    I --> J["Setup tab: update agents over Wi-Fi"]
```

### What runs when

| Event | CI (`ci.yml`) | Build Arena (`release.yml`) |
|---|---|---|
| Push to a branch, pull request | Yes | No |
| Push or merge to `main`, only `.md` files or folders outside the program | Yes | No |
| Push or merge to `main` with changes in `server/`, `dashboard/`, `agent/`, `packaging/` or `release.yml` | Yes | Pre-release `build-N` |
| `v*` tag | Yes | Release with the name of the tag |
| Run workflow (by hand) on `main` | No | Pre-release `build-N` |
| Run workflow (by hand) on another branch | No | No release. The archive is on the run page for 14 days |

CI has three jobs: `server` (tests), `dashboard` (lint, build, types match the server) and `agent` (compiles). Build Arena runs the same three jobs first, so a program with failed checks is never published.

### Pre-release or release

| | Pre-release `build-N` | Release `v*` |
|---|---|---|
| Made by | A merge to `main` | A person who pushes a tag |
| Checked | Only by the automatic checks | Also by hand on a headset, before the tag |
| Use it for | Tests | The arena |

### Release a new version

1. **Make a branch** from the latest `main`:

   ```bash
   git switch main && git pull
   git switch -c feat/battery-alert
   ```

2. **Commit and push.** CI checks the branch. If you changed `agent/`, also do the steps in [If the agent changed](#if-the-agent-changed).

   ```bash
   git push -u origin feat/battery-alert
   ```

3. **Open a pull request and merge it** when CI is green. If the program changed, GitHub makes a pre-release, for example `build-6`.

   ```bash
   gh pr create
   gh pr merge --merge
   ```

4. **Check the pre-release by hand** on headset 203. If you find a bug, fix it in a new branch and check the next build.
5. **Put a tag on the commit you checked.** Here `build-6` means "the commit this build was made from". Without it, the tag goes on your current commit, which may be a different one.

   ```bash
   git fetch --tags
   git tag -a v1.0.0 build-6 -m "First arena release"
   git push origin v1.0.0
   ```

6. **Install it at the arena** when GitHub has published the release: [install guide](install-guide.md#back-up-update-or-move-arena).

In Claude Code, `/release` runs the checks, writes the notes and makes the tag. It tags the current commit, so use it only when that commit is already checked on a headset.

### Version numbers

We use SemVer (semantic versioning): `vMAJOR.MINOR.PATCH`.

| Part | Raise it when | Example |
|---|---|---|
| PATCH | You only fixed bugs | `v1.0.0` → `v1.0.1` |
| MINOR | You added a feature, and everything old still works | `v1.0.1` → `v1.1.0` |
| MAJOR | Something old stops working without manual work, for example headsets need a new setup by cable | `v1.1.0` → `v2.0.0` |

- When you raise a number, the numbers to the right of it go back to 0.
- If a release has several changes, the biggest one decides.
- Never move or reuse a published tag. If `v1.0.0` has a bug, release `v1.0.1`.
- Do not tag every merge. Make a tag only for a version that goes to the arena.
- The agent has its own version in `agent/app/build.gradle.kts`. It does not have to match the program version.

### If the agent changed

GitHub does not build the agent for the program. It has no signing key, and Android accepts an update only if it is signed with the same key. So GitHub takes the ready file `packaging/prebuilt/agent.apk` from the repository.

Before you merge a change in the agent:

1. Raise `versionCode` and `versionName` in `agent/app/build.gradle.kts`.
2. Build on the Mac that has the signing key (`~/.android/debug.keystore`):

   ```bash
   cd server && JAVA_HOME=/opt/homebrew/opt/openjdk@17 uv run python ../packaging/build.py
   ```

3. Commit the new `packaging/prebuilt/`.

If you raise the version but forget steps 2 and 3, Build Arena stops with an error. **If you also forget step 1, there is no error, and the program gets the old agent.**

If the key is lost, installed agents can't be updated. Where to keep it is still open ([ADR-0024](../adr/0024-agent-signing-key.md)).

### Why installation is by hand

A new version restarts the server, and headsets lose the connection for a short time. This must not happen during a game. Steps: [install guide](install-guide.md#back-up-update-or-move-arena).

### If something fails

| What you see | What to do |
|---|---|
| A job in CI is red | Open the run, then the red job. The error is at the end of the log. Run the same command from section 6 on your computer |
| `packaging/prebuilt/agent.apk is …, the code is …` | The agent changed: do the steps above |
| "Types match the server models" failed | Run `npm run gen:types` in `dashboard/` and commit the result |
| A merge to `main` made no release | Check that the program changed, then look at the run in Actions → **Build Arena** |
| A server test failed, but the same commit passed before | Press **Re-run failed jobs**. If it repeats, fix the test |

Building the program on your own computer: [packaging/README.md](../../packaging/README.md).

## 8. Find a problem

| What you see | Where to look |
|---|---|
| Server does not start | `HM_ADMIN_TOKEN` is missing, or port 8000 is busy |
| Fake agent gets 401 | Its `HM_ADMIN_TOKEN` is different from the server's |
| Headset never comes online | Server address in the agent, Wi-Fi, firewall. `agent rejected` in the server log means a wrong id or token |
| Command ends with `no_adb` | `adb` status on the card. Usually nobody tapped "Always allow on this network" |
| Command ends with `timeout` | Agent log: did the command arrive, did it hang in ADB? |
| Dashboard types do not match | Run `npm run gen:types` |

Program log: `arena.log` in the data folder. The development server writes to the terminal.

## 9. What is not finished

These parts are written but not checked on a real device (state on 2026-11-25):

- agent 0.11.4 ([T-001](../tasks/T-001-check-agent-0-11-4.md));
- Install, Update and Remove on the Setup tab ([T-005](../tasks/T-005-check-setup-tab.md));
- `Arena.exe` on a real Windows computer ([T-006](../tasks/T-006-check-arena-exe.md));
- **Request access** and keeping the ADB key longer than 7 days ([T-007](../tasks/T-007-check-adb-access.md)).

Current list: [task board](../tasks/BOARD.md).
