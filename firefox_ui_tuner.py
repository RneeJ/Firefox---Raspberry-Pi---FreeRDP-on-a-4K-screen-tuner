#!/usr/bin/env python3
import http.server
import socketserver
import json
import os
import re
import glob
import subprocess

PORT = 8089

def find_profile_dir():
    profiles = glob.glob(os.path.expanduser("~/.mozilla/firefox/*.default*"))
    if profiles:
        return profiles[0]
    return os.path.expanduser("~/.mozilla/firefox/iuzgjcnx.default-release")

PROFILE_DIR = find_profile_dir()
CHROME_DIR = os.path.join(PROFILE_DIR, "chrome")
USER_CHROME_PATH = os.path.join(CHROME_DIR, "userChrome.css")
USER_CONTENT_PATH = os.path.join(CHROME_DIR, "userContent.css")

DEFAULT_VALUES = {
    "tb": 15,
    "th": 36,
    "url": 16,
    "menu": 13,
    "pad": 3,
    "fly": 18,
    "tab_preview": 12,
    "tooltip": 12,
    "newtab_scale": 65
}

def get_current_values():
    vals = DEFAULT_VALUES.copy()
    if os.path.exists(USER_CHROME_PATH):
        with open(USER_CHROME_PATH, "r", encoding="utf-8") as f:
            content = f.read()
        m = re.search(r"/\* TUNER_STATE: (\{.*?\}) \*/", content)
        if m:
            try:
                vals.update(json.loads(m.group(1)))
            except Exception:
                pass
    return vals

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Firefox 4K UI Tuner</title>
<style>
  body { font-family: system-ui, sans-serif; max-width: 640px; margin: 30px auto; padding: 20px; background: #1e1e2e; color: #cdd6f4; }
  h1 { color: #89b4fa; font-size: 24px; margin-bottom: 5px; }
  p.path { font-size: 12px; color: #a6adc8; margin-top: 0; margin-bottom: 20px; word-break: break-all; }
  .control { background: #313244; padding: 14px 20px; border-radius: 8px; margin-bottom: 12px; }
  label { display: flex; justify-content: space-between; font-weight: bold; margin-bottom: 8px; font-size: 15px; }
  input[type=range] { width: 100%; cursor: pointer; }
  .buttons { display: flex; gap: 10px; margin-top: 20px; }
  button { flex: 1; padding: 12px; font-size: 16px; font-weight: bold; border: none; border-radius: 6px; cursor: pointer; }
  .save { background: #a6e3a1; color: #11111b; }
  .restart { background: #f38ba8; color: #11111b; }
  #status { margin-top: 15px; font-weight: bold; color: #f9e2af; text-align: center; }
</style>
</head>
<body>
  <h1>Firefox 4K UI Tuner</h1>
  <p class="path">Profile: __PROFILE_DIR__</p>
  
  <div class="control">
    <label><span>Toolbar & Tabs Text:</span> <span id="val_tb">__TB__ px</span></label>
    <input type="range" id="tb" min="10" max="24" value="__TB__" oninput="val_tb.innerText = this.value + ' px'">
  </div>

  <div class="control">
    <label><span>Tab Height:</span> <span id="val_th">__TH__ px</span></label>
    <input type="range" id="th" min="24" max="50" value="__TH__" oninput="val_th.innerText = this.value + ' px'">
  </div>

  <div class="control">
    <label><span>Address Bar Text:</span> <span id="val_url">__URL__ px</span></label>
    <input type="range" id="url" min="10" max="24" value="__URL__" oninput="val_url.innerText = this.value + ' px'">
  </div>

  <div class="control">
    <label><span>Context & Bookmark Menus Text:</span> <span id="val_menu">__MENU__ px</span></label>
    <input type="range" id="menu" min="9" max="22" value="__MENU__" oninput="val_menu.innerText = this.value + ' px'">
  </div>

  <div class="control">
    <label><span>Menu Item Padding:</span> <span id="val_pad">__PAD__ px</span></label>
    <input type="range" id="pad" min="1" max="10" value="__PAD__" oninput="val_pad.innerText = this.value + ' px'">
  </div>

  <div class="control">
    <label><span>Hamburger Menu & Fly-outs Text:</span> <span id="val_fly">__FLY__ px</span></label>
    <input type="range" id="fly" min="10" max="24" value="__FLY__" oninput="val_fly.innerText = this.value + ' px'">
  </div>

  <div class="control">
    <label><span>Tab Hover Preview Text:</span> <span id="val_tab_preview">__TAB_PREVIEW__ px</span></label>
    <input type="range" id="tab_preview" min="9" max="20" value="__TAB_PREVIEW__" oninput="val_tab_preview.innerText = this.value + ' px'">
  </div>

  <div class="control">
    <label><span>Button Tooltips & Link Preview:</span> <span id="val_tooltip">__TOOLTIP__ px</span></label>
    <input type="range" id="tooltip" min="9" max="20" value="__TOOLTIP__" oninput="val_tooltip.innerText = this.value + ' px'">
  </div>

  <div class="control">
    <label><span>New Tab Shortcuts & Sponsored Text Scale:</span> <span id="val_newtab_scale">__NEWTAB_SCALE__ %</span></label>
    <input type="range" id="newtab_scale" min="45" max="100" value="__NEWTAB_SCALE__" oninput="val_newtab_scale.innerText = this.value + ' %'">
  </div>

  <div class="buttons">
    <button class="save" onclick="saveSettings(false)">Save Only</button>
    <button class="restart" onclick="saveSettings(true)">Save & Restart Firefox</button>
  </div>
  <div id="status"></div>

<script>
function saveSettings(restart) {
  const data = {
    tb: parseInt(document.getElementById('tb').value),
    th: parseInt(document.getElementById('th').value),
    url: parseInt(document.getElementById('url').value),
    menu: parseInt(document.getElementById('menu').value),
    pad: parseInt(document.getElementById('pad').value),
    fly: parseInt(document.getElementById('fly').value),
    tab_preview: parseInt(document.getElementById('tab_preview').value),
    tooltip: parseInt(document.getElementById('tooltip').value),
    newtab_scale: parseInt(document.getElementById('newtab_scale').value),
    restart: restart
  };
  document.getElementById('status').innerText = "Saving settings...";
  fetch('/save', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(data)
  })
  .then(res => res.text())
  .then(txt => { document.getElementById('status').innerText = txt; });
}
</script>
</body>
</html>
"""

class ReusableTCPServer(socketserver.TCPServer):
    allow_reuse_address = True

class Handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        vals = get_current_values()
        page = HTML_TEMPLATE
        page = page.replace("__PROFILE_DIR__", PROFILE_DIR)
        page = page.replace("__TB__", str(vals["tb"]))
        page = page.replace("__TH__", str(vals["th"]))
        page = page.replace("__URL__", str(vals["url"]))
        page = page.replace("__MENU__", str(vals["menu"]))
        page = page.replace("__PAD__", str(vals["pad"]))
        page = page.replace("__FLY__", str(vals["fly"]))
        page = page.replace("__TAB_PREVIEW__", str(vals["tab_preview"]))
        page = page.replace("__TOOLTIP__", str(vals["tooltip"]))
        page = page.replace("__NEWTAB_SCALE__", str(vals["newtab_scale"]))

        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page.encode("utf-8"))

    def do_POST(self):
        if self.path == '/save':
            length = int(self.headers['Content-Length'])
            data = json.loads(self.rfile.read(length).decode('utf-8'))
            state_keys = ["tb", "th", "url", "menu", "pad", "fly", "tab_preview", "tooltip", "newtab_scale"]
            state_json = json.dumps({k: data[k] for k in state_keys})

            fly_icon = max(12, int(data['fly'] * 1.1))
            nt_scale = round(data['newtab_scale'] / 100.0, 2)
            nt_title_px = max(9, round(13 * nt_scale, 1))
            nt_sub_px = max(8, round(11 * nt_scale, 1))
            nt_tile_px = max(48, int(96 * nt_scale))
            nt_icon_px = max(24, int(48 * nt_scale))

            user_chrome_css = f"""/* TUNER_STATE: {state_json} */
/* Auto-generated by Firefox 4K UI Tuner */

/* 1. Toolbar & Tabs */
#navigator-toolbox {{
  font-size: {data['tb']}px !important;
}}
.tabbrowser-tab {{
  min-height: {data['th']}px !important;
  max-height: {data['th']}px !important;
}}

/* 2. Address Bar & Search Bar */
#urlbar, .searchbar-textbox {{
  font-size: {data['url']}px !important;
  min-height: {data['url'] + 18}px !important;
}}

/* 3. Context Menus & Bookmark Popups */
menupopup, menu, menuitem, menucaption {{
  font-size: {data['menu']}px !important;
}}
menupopup menuitem, menupopup menu {{
  padding-top: {data['pad']}px !important;
  padding-bottom: {data['pad']}px !important;
}}

/* 4. Hamburger Menu & Panel Fly-outs */
#appMenu-popup, #appMenu-mainView, .panel-subview-body, .panel-header,
#downloadsPanel, #unified-extensions-panel, #BMB_bookmarksPopup,
panel[type="arrow"] .subviewbutton,
#appMenu-popup .subviewbutton,
#appMenu-popup .toolbarbutton-text {{
  font-size: {data['fly']}px !important;
}}
#appMenu-popup .subviewbutton,
panel[type="arrow"] .subviewbutton {{
  padding-top: {data['pad']}px !important;
  padding-bottom: {data['pad']}px !important;
}}
#appMenu-popup .toolbarbutton-icon,
panel[type="arrow"] .toolbarbutton-icon {{
  width: {fly_icon}px !important;
  height: {fly_icon}px !important;
}}

/* 5. Tab Hover Preview Panel */
#tab-preview-panel,
#tab-preview-panel .tab-preview-title,
#tab-preview-panel .tab-preview-uri {{
  font-size: {data['tab_preview']}px !important;
}}

/* 6. Button Tooltips & Bottom-Left Link Preview */
tooltip, #tooltip, #statuspanel-label {{
  font-size: {data['tooltip']}px !important;
}}
"""

            user_content_css = f"""/* Auto-generated by Firefox 4K UI Tuner */
@-moz-document url("about:newtab"), url("about:home") {{
  /* Scale Top Sites / Shortcuts & Sponsored Tiles without shrinking Recent Activity */
  .top-sites-list .top-site-outer {{
    width: {nt_tile_px + 24}px !important;
    padding: 4px !important;
  }}
  .top-sites-list .top-site-outer .tile {{
    width: {nt_tile_px}px !important;
    height: {nt_tile_px}px !important;
  }}
  .top-sites-list .top-site-outer .top-site-icon {{
    width: {nt_icon_px}px !important;
    height: {nt_icon_px}px !important;
  }}
  .top-sites-list .top-site-outer .title,
  .top-sites-list .top-site-outer .title span,
  .top-sites-list .top-site-outer .sponsored-label {{
    font-size: {nt_title_px}px !important;
    line-height: 1.2 !important;
  }}
  .top-sites-list .top-site-outer .title .sponsored-label {{
    font-size: {nt_sub_px}px !important;
  }}
}}
"""

            os.makedirs(CHROME_DIR, exist_ok=True)
            with open(USER_CHROME_PATH, "w", encoding="utf-8") as f:
                f.write(user_chrome_css)
            with open(USER_CONTENT_PATH, "w", encoding="utf-8") as f:
                f.write(user_content_css)

            self.send_response(200)
            self.end_headers()

            if data.get('restart'):
                self.wfile.write("Saved! Restarting Firefox...".encode("utf-8"))
                lock_file = os.path.join(PROFILE_DIR, ".parentlock")
                cmd = f"sleep 1 && killall -9 firefox; rm -f '{lock_file}'; DISPLAY=$DISPLAY nohup firefox >/dev/null 2>&1 &"
                subprocess.Popen(cmd, shell=True)
            else:
                self.wfile.write("Saved! Restart Firefox manually to apply changes.".encode("utf-8"))

if __name__ == "__main__":
    with ReusableTCPServer(("127.0.0.1", PORT), Handler) as httpd:
        print(f"Firefox 4K UI Tuner running at: http://localhost:{PORT}")
        print(f"Target profile directory: {PROFILE_DIR}")
        httpd.serve_forever()
