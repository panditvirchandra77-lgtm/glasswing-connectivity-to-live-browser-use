# Step 1 — Live Browser (noVNC)

Ek real Chrome jo tu phone/desktop par **live dekh sakta hai**. Iske bina browser-use ka agent bhi andha hai.

## 1.1 Xvfb (virtual display)

```bash
Xvfb :2 -screen 0 1280x800x24 &
DISPLAY=:2 google-chrome --no-sandbox --disable-dev-shm-usage \
  --remote-debugging-port=9222 \
  --user-data-dir=/workspace/vnc/chrome-profile &
```

- `:2` = display (Xvnc/X11)
- `:9222` = **CDP** (baad me browser-use isi se judega)
- `chrome-profile` = session/cookies persist

## 1.2 noVNC server (websockify → VNC)

```bash
# x11vnc ko Xvfb display se jodo
x11vnc -display :2 -rfbauth /workspace/vnc/.vnc-pass -forever -shared &
# websockify: noVNC ko VNC se jodo
websockify --web /workspace/vnc/novnc-root 6080 localhost:5902 &
```

- `:5902` = VNC port
- `:6080` = websockify (noVNC web)

## 1.3 Funnel (internet se reachable — optional)

Tailscale funnel se HTTPS par kholo:

```bash
/workspace/opt/tailscale/tailscale --socket=/tmp/tailscaled.sock \
  funnel --bg 8443
```

Funnel URL: `https://<box>.ts.net:8443/vnc.html`

## 1.4 Verify

```bash
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:6080/vnc.html
# 200 = noVNC live
```

**NEXT:** `docs/02-cdp-connect.md`
