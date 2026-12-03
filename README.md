# Firefox 4K UI Tuner for Raspberry Pi 5 (over FreeRDP)

A lightweight, web-based Python utility and CSS customization setup designed to fix Firefox display corruption and UI scaling issues when running a **Raspberry Pi 5** at **4K resolution (3840x2160)** over **FreeRDP / xrdp**.

This would probably also adres Firefox display issues on : 
- Other screen resolutions as well.
- Remmina. A popular multiprotocol remote desktop client for Linux that uses libfreerdp via its RDP plugin.
- GNOME Connections. The default, lightweight remote desktop app for the GNOME desktop environment.
- KRDC. The official remote desktop client for the KDE Plasma desktop environment.
- Thincast Remote Desktop Client. A commercial, cross-platform RDP client built directly on top of the FreeRDP library.
- Vinagre. A legacy remote desktop viewer for GNOME.
- Apache Guacamole. A clientless remote desktop gateway that streams RDP, VNC, and SSH sessions to a web browser, relying on libfreerdp to translate RDP traffic.
- Omnissa Horizon Client (formerly VMware Horizon). Uses FreeRDP on Linux to establish RDP connections to virtual desktops and published applications.
- Royal TSX / Royal Apps. Uses community-maintained FreeRDP plugins to power RDP connections on non-Windows platforms.
- Weston (and WSLg). The reference Wayland compositor uses FreeRDP in its rdp-backend to render Linux GUI apps over RDP—most notably powering Windows Subsystem for Linux GUI (WSLg).
- LightDM. Supports remote RDP login sessions using the lightdm-remote-session-freerdp module.

---

## Why This Project Exists
I like to run my Raspberry Pi 5 over RDP. It is sharper, smoother and much quicker than the Rasp-connect option. 
As a Firefox user i want to run all of my Firefox instances (on Raspberry/Windows/Ubuntu/IOS/Android) nice and kind of the same.
But running Firefox on a Raspberry Pi 5 over RDP on a 4 K screen wasn't nice at all.

Running Firefox on a Raspberry Pi 5 over RDP on a 4K display presents two major hurdles:
1. **Display Corruption:** Hardware acceleration conflicts with virtual RDP framebuffers, resulting in blank or scrambled browser windows.
2. **Unbalanced UI Scaling:** Setting `layout.css.devPixelsPerPx` to `2.0` makes web content crisp and readable at 4K, but blows up toolbars, tabs, context menus, hamburger fly-outs, tooltips, and New Tab shortcuts to over- or undersized proportions.

This repository provides a complete setup guide alongside **`firefox_ui_tuner.py`**, a local web interface that lets you fine-tune individual Firefox UI elements via sliders and automatically updates `userChrome.css` and `userContent.css`.

**It is easy to setup and use, run it once whenever you want to change your Firefox UI.**

---

## Prerequisites & Initial Raspberry Pi 5 Setup

### 1. Install Firefox
```bash
sudo apt update && sudo apt install firefox -y
```

### 2. Disable Hardware Acceleration (Fixes RDP Screen Glitches)
Generate a default Firefox profile and disable GPU acceleration so Firefox renders cleanly inside an RDP session:
```bash
firefox --headless &
sleep 5
killall firefox
echo 'user_pref("layers.acceleration.disabled", true);' >> ~/.mozilla/firefox/*.default-release/prefs.js
```

### 3. Enable Custom Stylesheets & 200% Page Scaling
1. Launch Firefox and navigate to `about:config`.
2. Accept the risk warning and configure the following two preferences:
   * **`layout.css.devPixelsPerPx`**: Set to **`2.0`** (scales web pages cleanly for 4K). For other screen resolutions change down or up in steps of 0,3 - 0,5.
   * **`toolkit.legacyUserProfileCustomizations.stylesheets`**: Set to **`true`** (allows `userChrome.css` and `userContent.css` overrides).

### 4. Recommended FreeRDP Launch Command
When connecting from Ubuntu (26.04.1 LTS) to your Raspberry Pi 5 (Debian GNU/Linux 12 (bookworm)) from your client machine this works for me :
```bash
xfreerdp /v:<PI_IP_ADDRESS> /u:<USERNAME> /p:<PASSWORD> /sec:tls /size:3840x2160 /monitors:1 +clipboard
```
For Dutch users on an international keyboard (€ on 5) add : /kbd:layout:0x00020409,lang:0x00000413

**You also need to install `xrdp` on your Raspberry PI and `freerdp3` on your linux client**

---

## Using the Firefox 4K UI Tuner (`firefox_ui_tuner.py`)

### 1. Download & Run
Place `firefox_ui_tuner.py` in your home directory (`~/`) and start the local configuration server:
```bash
python3 ~/firefox_ui_tuner.py
```

*(Note: If your Firefox profile folder name differs from `*.default-release`, verify the `PROFILE_DIR` path inside `firefox_ui_tuner.py`).*

### 2. Adjust UI Proportions in Your Browser
1. Open **`http://localhost:8089`** in Firefox.
2. Adjust the sliders to match your screen size and viewing distance:
   * **Toolbars & Tabs Text (`px`)**
   * **Tab Height (`px`)**
   * **Address Bar Text (`px`)**
   * **Context & Text Menus (`px`)**
   * **Menu Item Padding (`px`)**
   * **Hamburger Menu & Panel Fly-outs (`px`)**
   * **Tab Preview Flyover Text (`px`)**
   * **Button Tooltips & Status Bar (`px`)**
   * **New Tab Shortcuts & Sponsored Text Scale (`%`)** *(scales top sites without shrinking Recent Activity)*
3. Click **Opslaan & Herstart Firefox / Save & Restart Firefox** to write the generated CSS rules and automatically relaunch Firefox.
4. Once satisfied, return to your terminal and press **`Ctrl + C`** to stop the local Python server.

---

## Generated Files

The tuner automatically manages two stylesheet files inside your Firefox profile's `chrome/` directory (`~/.mozilla/firefox/<profile>.default-release/chrome/`):
* **`userChrome.css`**: Controls browser chrome elements (tabs, URL bar, context menus, hamburger fly-outs, tab previews, and tooltips) and stores your current slider state in a JSON header comment.
* **`userContent.css`**: Controls internal `about:newtab` and `about:home` shortcut tiles and labels.

---

## Troubleshooting

* **"Firefox is already running, but is not responding"**:
  If a background process hangs during a restart, clear it manually:
  ```bash
  killall -9 firefox
  rm -f ~/.mozilla/firefox/*.default-release/.parentlock
  ```

---

## Credits

* **Concept, Testing, Hardware Verification & Documentation:** Developed and tested on Raspberry Pi 5 (4K FreeRDP environment) by **RneeJ**.
* **Code Generation, CSS Architecture & Documentation:** Created with **Gemini (Google AI)** — collaborative troubleshooting, Python web tuner backend, and Firefox XUL/Shadow-DOM stylesheet engineering.

This tool is probably not complete....
