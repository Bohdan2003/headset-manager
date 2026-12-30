# Arena: install guide

For the person who installs Arena at a VR arena: the program on the computer, then the headsets.
You do this once. Daily work is in the [user guide](user-guide.md). Building from source is in the [developer guide](developer-guide.md).

> **State on 2026-12-30:** `Arena.exe` on a real Windows computer and the **Install** button on a real headset are not checked yet ([T-006](../tasks/T-006-check-arena-exe.md), [T-005](../tasks/T-005-check-setup-tab.md)). For the first installation, have the developer available. Finish one headset completely before you start the others.

```mermaid
flowchart LR
    A["1. Network"] --> B["2. Arena program"]
    B --> C["3. Check the connection"]
    C --> D["4. Developer mode"]
    D --> E["5. Set up each headset by cable"]
    E --> F["6. Final check"]
```

## What you need

| What | Details |
|---|---|
| Computer | Windows, or a Mac with Apple silicon (M1 or newer). It stays on while the arena works |
| Wi-Fi | One local network for the computer and all headsets. Arena itself does not need the internet |
| Router access | To reserve an address for the computer |
| USB cable | It must carry data. Some cables only charge |
| Meta account | The headset owner's account, with the right to use developer mode (step 4) |
| Arena archive | `Arena-windows.zip` or `Arena-mac.zip`. See [Get the Arena archive](#get-the-arena-archive) |
| Games | Already installed on the headsets. Arena starts games, but does not install them |

Downloads and developer mode need the internet. Do them before you go to an arena without it.

## 1. Prepare the network

1. Connect the computer to the arena network, by network cable if possible.
2. In the router, **reserve the computer's IP address** (often called "DHCP reservation" or "static lease"). The computer then always gets the same address.
3. Connect every headset to the arena Wi-Fi.
4. Do not use a guest network. It often blocks devices from seeing each other.
5. Turn off VPN on the computer. Arena could take the VPN address instead of the arena address.

**Do not skip step 2.** Each headset remembers the computer's address during setup. If the address changes later, every headset must be set up again by cable.

## 2. Install the Arena program

The program already contains the server, the dashboard, the headset app and `adb` (Android's tool for talking to a headset by cable). You do not install them separately.

### Get the Arena archive

GitHub builds the archives. The repository is private, so you must be signed in to a GitHub account that has access to it. If you have no access, ask the developer to send you the archive.

1. Open [Releases](https://github.com/Bohdan2003/headset-manager/releases).
2. Choose a version:
   - **Latest** (for example `v1.0.0`): a version chosen for the arena. Take this one if it exists.
   - **Pre-release** (for example `build-12`): made automatically after a code change. It may not be tested on a headset. Ask the developer before you use it at the arena.
3. Under **Assets**, download `Arena-windows.zip` or `Arena-mac.zip`.

**If the Releases page is empty,** take the archive from GitHub Actions:

1. Open [Actions → Build Arena](https://github.com/Bohdan2003/headset-manager/actions/workflows/release.yml). Do not use the **CI** workflow: it only runs checks and has no archives.
2. Open the newest run with a green check mark.
3. Scroll down to **Artifacts** and click `Arena-windows.zip` or `Arena-mac.zip`. If they have expired, ask the developer for a new build.
4. GitHub packs the download into one more zip. Unzip it, and if you see another `Arena-….zip` inside, unzip that too.

How to make a release: [packaging/README.md](../../packaging/README.md#github-actions).

### Windows

1. Unzip `Arena-windows.zip`.
2. Move the **whole** `Arena` folder to a permanent place, for example `C:\Arena`. `Arena.exe` does not work without the other files in the folder.
3. Double click `Arena.exe`.
4. If Windows Firewall asks, allow access for **private networks**. Without this, headsets can't connect.
5. In the Windows network settings, check that the arena network is set to **Private**.

If the computer does not see a headset by cable in step 5, install the [Oculus ADB Drivers](https://developers.meta.com/horizon/downloads/package/oculus-adb-drivers/): unzip the archive, right click `android_winusb.inf` and choose **Install**.

### Mac

1. Unzip `Arena-mac.zip` and move `Arena.app` to **Applications**.
2. Double click it. macOS blocks the first start, because the program is not signed with an Apple certificate.
3. Open **System Settings → Privacy & Security**, scroll down to **Security** and click **Open Anyway**. The button is there for about an hour after step 2.
4. If macOS asks about incoming connections, click **Allow**.

On macOS 14 and older, you can instead right click `Arena.app` and choose **Open**.
Do this only with an archive that came from our developer.

### First start

1. Wait until the Arena window says **Running**. The dashboard opens in the browser.
2. Create a password: at least 8 characters, the same for everyone at the arena.
3. Look at **Network address** in the Arena window. It must be the address that you reserved, for example `http://192.168.50.74:8000`. If it is different, fix the network, then close Arena and start it again.

Also do this on the computer:

- Turn off automatic sleep. When the computer sleeps, all headsets go offline.
- Always start Arena from the **same computer user**. Another user gets an empty Arena without your headsets.

## 3. Check the connection

Do this before you set up a headset. It finds most network problems early.

1. Put on a headset and open the browser in it.
2. Type the **Network address** from the Arena window, with `:8000` at the end.
3. You should see the Arena sign-in page. You do not need to sign in.

If the page does not open, check the Wi-Fi name in the headset, the firewall on the computer, and the guest network or "client isolation" setting in the router. Do not continue until it opens.

## 4. Turn on developer mode

Developer mode lets a computer install our app by cable. Do this for every headset, with a phone that has the Meta Horizon app.

1. The Meta account must be verified and belong to a developer team. Meta explains how in [Enable developer mode](https://developers.meta.com/horizon/documentation/android-apps/enable-developer-mode).
2. On the phone, open **Meta Horizon** and choose the headset.
3. Open **Headset Settings → Developer Mode** and turn it on.

Meta sometimes changes these menus. If the names are different, follow the Meta page.

Leave developer mode on. Arena needs it all the time, not only for setup.

## 5. Set up each headset

Work on the Arena computer: the **Setup** tab does not work on other devices. Set up **one headset at a time**, and close other programs that use headsets by cable, such as SideQuest or Meta Quest Developer Hub.

1. Turn on the headset and check that it is on the arena Wi-Fi.
2. Connect it to the computer by USB cable and open the **Setup** tab.
3. If the card says **Needs permission**, put on the headset and allow USB debugging for this computer.
4. Type a name, for example `Headset 07`. Put a sticker with the same name on the headset.
5. Press **Install**.
6. Put on the headset again. A **second** USB debugging window appears. Tick **Always allow from this computer**, then press **Allow**. You have 2 minutes.
7. Wait for **Done** on the Setup tab.
8. Disconnect the cable and reboot the headset.
9. Put it on and tap **Always allow on this network**.
10. Check the card on the dashboard: **online** and **Close and restart available**.

Why there are two USB windows: the first lets the computer talk to the headset. The second is for a new key that belongs only to this headset. Our app uses that key to close games and reboot. Without the tick the key is not saved, and Install stops with an error.

> Allow these windows only while you are doing the setup yourself. An unknown computer that you allow gets access to the headset.

**If Install stops with an error** and the card already shows an installed version, there is no Install button any more. Press **Remove**, then type the name and press **Install** again.

## 6. Final check

Do this with every headset:

- [ ] The card is **online** and shows the battery level.
- [ ] The card says **Close and restart available**.
- [ ] **Launch** starts a game.
- [ ] With **Protection** on, the headset returns to the game after you leave it.
- [ ] **Close** closes the game.

Then check the whole arena:

- [ ] Close Arena and start it again. All headsets come back online by themselves, usually in less than a minute.
- [ ] The dashboard opens on another device through the Network address.
- [ ] Operators know the password and have the [user guide](user-guide.md).
- [ ] Operators know that they must tap **Always allow on this network** after every power on.

## Problems during installation

| Problem | What to do |
|---|---|
| Arena says "already running", but the page that opens is not Arena | Another program uses port 8000. Close it and start Arena again |
| The window says "Failed to start" | Send `arena.log` to the developer. The window shows where the file is |
| The Network address is wrong or says "no network" | Check the network and turn off VPN, then start Arena again |
| "No headsets connected" on the Setup tab | Try another cable and USB port. Check developer mode. On Windows, install the driver (step 2) |
| "Needs permission", but no window in the headset | Keep the headset awake, disconnect the cable and connect it again |
| "Not responding" | Disconnect the cable and connect it again |
| "Not allowed in the headset within 2 minutes" | Remove, then Install again, and answer the second window in time |
| "“Always allow from this computer” was not ticked" | Remove, then Install again, and tick the box |
| "Installed agent is signed with another key" | Press Remove, then Install |
| Install is done, but the headset stays offline | Repeat step 3 in this headset. Check that the Network address was right during setup. If it was wrong: Remove, then Install |

Problems after installation: [user guide](user-guide.md#fix-a-problem).

## Back up, update or move Arena

All data is in one folder, separate from the program:

- Windows: `%APPDATA%\Arena`
- Mac: `~/Library/Application Support/Arena`

**Never delete this folder.** The file `headsets.db` in it lets the headsets connect. Without it, every headset must be set up again. The folder also has secret files, so do not send it to other people.

**Back up:** stop Arena, then copy the whole folder to a safe place. Do this after you add headsets and before every update.

**Update the program,** when nobody is playing:

1. Stop Arena and make a backup.
2. Replace the old `Arena` folder or `Arena.app` with the new one. The data stays.
3. Start Arena and wait for the headsets to come online.
4. Open **Setup** and update the headsets: [user guide, section 7](user-guide.md#7-update-the-agent).

**Move to another computer:** stop Arena on the old computer, install it on the new one, and copy the data folder before the first start. In the router, give the new computer the **same IP address**. Then the headsets should connect without a new setup. We have not tested this yet, so keep the old computer until all headsets are online. Never run both computers at the same time.
