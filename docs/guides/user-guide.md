# Arena: user guide

For operators at the VR arena. You do not need technical knowledge.
First installation: see the [install guide](install-guide.md). Developers: see the [developer guide](developer-guide.md).

## What Arena does

Arena shows all your Meta Quest headsets on one page and lets you control them from the computer. You can start games, close them, keep players inside a game, and see battery levels and statistics.

```mermaid
flowchart LR
    O["Operator"] -->|"clicks in a browser"| D["Dashboard"]
    D <--> P["Arena program on the arena computer"]
    P <-->|"arena Wi-Fi"| H1["Headset 01"]
    P <-->|"arena Wi-Fi"| H2["Headset 02"]
    P <-->|"arena Wi-Fi"| H3["Headset 03"]
```

| Word | Meaning |
|---|---|
| **Arena program** | The program on the arena computer. It must run all the time while you work |
| **Dashboard** | The web page where you control the headsets |
| **Agent** | Our small app inside each headset. It talks to the Arena program |
| **Protection** | A mode that keeps the player in the game |

Arena does not need the internet. The computer and the headsets must be in the same local network.

## Your working day

```mermaid
flowchart TD
    A["Start the Arena program"] --> B["Turn on the headsets"]
    B --> C["In each headset: tap 'Always allow on this network'"]
    C --> D{"All cards are online and say 'Close and restart available'?"}
    D -->|No| E["See 'Fix a problem' below"]
    E --> D
    D -->|Yes| F["Select headsets, choose a game, press Launch"]
    F --> G["Turn on Protection"]
    G --> H["Players play"]
    H --> I["Press Close. Protection turns off by itself"]
    I --> J{"More players today?"}
    J -->|Yes| F
    J -->|No| K["Turn off the headsets and charge them"]
```

## 1. Start Arena

1. Double click the Arena program: `Arena.app` on Mac, `Arena.exe` on Windows.
2. A small window opens. Wait for the word **Running**. The dashboard opens in the browser by itself.
3. The first time only: create a password (at least 8 characters). Everyone at the arena uses the same password.

You can also open the dashboard on another computer, tablet or phone in the same network. Type the **Network address** from the Arena window into the browser. The first password can be set only on the arena computer.

| Button in the Arena window | What it does |
|---|---|
| **Open dashboard** | Opens the dashboard in the browser |
| **Stop** | Stops Arena. Headsets go offline on the dashboard |
| **Reset password** | Removes the password and signs everyone out. Then you create a new one |

**Closing the Arena window also stops Arena.** Protection then stops working in the headsets after about 30 seconds.

## 2. Prepare the headsets

Do this after **every** power on or reboot:

1. Turn on the headset and put it on.
2. A window about wireless debugging appears. Tap **"Always allow on this network"**.
3. Look at the dashboard. The card must say **Close and restart available**.

Do not tap the simple "Allow": the window comes back after the first Wi-Fi problem.

If you skip this step, you can still launch games, turn on Protection and see the battery. But Close, Restart, Sleep, Reboot and Turn off do not work. Protection also can't wake the headset after a power button press.

If you closed the window by mistake, select the headset and press **Request access**. The window should appear again.

> Never allow a debugging window that you did not expect, for example when a headset is connected to an unknown computer.

## 3. Read the dashboard

### Tiles at the top

| Tile | Meaning |
|---|---|
| **Online** | How many headsets are connected |
| **In game** | How many headsets have a game open |
| **Battery < 20%** | A headset or a connected controller needs charging |
| **Awaiting confirmation** | Someone must tap "Always allow on this network" in these headsets |
| **Need setup** | These headsets must be set up again by cable |

### Headset card

| On the card | Meaning |
|---|---|
| **online** | The headset is connected |
| **asleep** | The screen is off. Commands do not work. Press the power button or put the headset on |
| **offline · 5m ago** | No connection, and when it was last seen |
| **charging** | The battery is filling up |
| **plugged in, not charging** | Power is connected, but it is too weak. Use a stronger charger or power bank |
| **not charging** | No power is connected |
| Controller bar with **off** | The controller is off or too far away. You see its last known battery level |
| **Now: …** | The open game, or "Not in a game" |
| 🛡 | Protection is on |
| Last line, for example "Close game · done" | The last command and its result |

To rename a headset, click its name, type a new one and press Enter. Esc cancels.

## 4. Control the headsets

Tick one or more cards, or press **Select all online**. A panel with commands appears at the bottom.

| Button | What it does | Needs "Always allow on this network" |
|---|---|---|
| **Launch** | Starts the chosen game | No |
| **Restart** | Closes the game and starts it again. Protection stays on | Yes |
| **Close** | Closes all running games, shows our waiting screen, turns Protection off | Yes |
| **Protection** | Turns Protection on or off | No |
| **Sleep** | Turns off the screen | Yes |
| **Reboot** | Restarts the headset. You must tap "Always allow on this network" again | Yes |
| **Turn off** | Powers the headset off | Yes |
| **Request access** | Shows the "Always allow" window again. Visible only when it is needed | No |

Good to know:

- "on 3 of 5" next to a game means that only 3 of the 5 selected headsets have it.
- You can't wake a sleeping headset or turn on a powered-off headset from the dashboard. Use the power button.
- A command for an offline headset is not saved for later. When the headset is back, press the button again.

### Protection

While Protection is on:

- if the player leaves the game, the headset returns to it in a few seconds;
- the headset does not sleep when someone takes it off;
- a long press on the power button does nothing;
- a short press on the power button **restarts the game**.

What to remember:

- Start a game first. Protection can't be turned on without a running game.
- If Protection is on for all selected headsets, a new game that you launch is protected too.
- If the switch says **partial**, Protection is on only for some selected headsets. Click it once to turn it on for all. Do this **before** you launch a new game, because otherwise Launch turns Protection off.
- Protection needs the connection to Arena. It stops after about 30 seconds without it, and works again when the connection is back.
- Holding the power button for about 10 seconds always turns the headset off. This can't be blocked.

## 5. Statistics

Open the **Statistics** tab and choose Today, 7 days or 30 days.

| Number | What it tells you |
|---|---|
| **Connection drops** | How often a headset lost the network by itself. Many drops can mean weak Wi-Fi in that place |
| **Charge interruptions** | Charging stopped before 100%. Check the cable and the power bank |
| **Battery life** | About how many hours a full battery lasts. If it gets lower over time, the battery is wearing out |
| **Play time** | How long games were open |
| **Exits** | The player went to the Meta menu and came back within a minute |
| **Protection returns** | How many times Protection brought the player back |
| **Player left / Ended by operator** | Who ended the game |

Statistics are about headsets and games. Arena does not collect data about players.

## 6. Add a new headset

You need a USB cable and the arena computer. The **Setup** tab works only on that computer. Developer mode must be on in the headset. On Windows you may also need the Oculus ADB Driver.

```mermaid
flowchart TD
    A["Connect the headset by USB cable"] --> B{"Setup tab says 'Needs permission'?"}
    B -->|Yes| C["Put on the headset and allow USB debugging for this computer"]
    B -->|No| D["Type a name, for example Headset 07"]
    C --> D
    D --> E["Press Install"]
    E --> F["In the headset: tick 'Always allow from this computer', then press Allow"]
    F --> G["Wait for Done"]
    G --> H["Reboot the headset, then tap 'Always allow on this network'"]
    H --> I["The card says 'Close and restart available'"]
```

The two windows in the headset look similar, but they are different:

| Window | When | What to choose |
|---|---|---|
| USB debugging | Once, during setup by cable | Tick **Always allow from this computer**, then Allow |
| Wireless debugging | After every power on | **Always allow on this network** |

You have 2 minutes to answer the USB window after you press Install.

### Set up a headset again

Do this when the card says **Not set up** or **Key rejected**, or when setup stopped with an error after the agent was installed:

1. Connect the headset by cable and open the Setup tab.
2. Press **Remove**. The name and the statistics stay in Arena.
3. Type the name and press **Install**.

## 7. Update the agent

On the arena computer, open **Setup** and find **Update over Wi-Fi**. Press **Update** next to a headset, or **Update all**. The headset must be online, awake and confirmed ("Always allow on this network"). Do it when nobody is playing.

"Update once with a cable" means the agent is too old for Wi-Fi updates. Connect the headset and press **Update** under "Connected by cable".

## Fix a problem

| Problem | What to do |
|---|---|
| "No connection to server" on the dashboard | Check that the Arena program is running on the arena computer |
| All headsets are offline | Check the Arena program and the Wi-Fi. On Windows, check that the firewall allows Arena. If the computer's network address changed, see below |
| One headset is offline | Check that it is on, awake and connected to the arena Wi-Fi. Then reboot it with the power button |
| "Confirmation needed in headset" | Put on the headset and tap "Always allow on this network". If there is no window, press Request access |
| "Not set up" or "Key rejected" | [Set up the headset again](#set-up-a-headset-again) |
| "headset is asleep" | Press the power button or put the headset on, then send the command again |
| "no response from headset" | Wait a few seconds and try again. If it repeats, reboot the headset |
| Protection says "Requires a running game" | Launch a game first |
| A game is not in the list | It is not installed on the selected headsets |
| "too many attempts" at sign in | Wait 30 seconds |
| Nobody knows the password | Press **Reset password** in the Arena window |
| The Arena program does not start | Send the file `arena.log` to the developer |

**If the computer's network address changed:** every headset remembers the address that the computer had during setup. Ask the person who manages the router to give the computer its old address back and to reserve it. Otherwise every headset must be set up again.

`arena.log` is in this folder:

- Mac: `~/Library/Application Support/Arena`
- Windows: `%APPDATA%\Arena`

**Never delete this folder or the file `headsets.db`.** Without it, Arena forgets all headsets and statistics.

## Never do this

- Do not use "Force stop" on the Arena agent in the headset settings. The headset goes offline and does not come back by itself.
- Do not do a factory reset without the developer. The headset must be set up again after it.
- Do not close the Arena window while people are playing.
