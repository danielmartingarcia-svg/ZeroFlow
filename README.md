# ZeroFlow

## Description
ZeroFlow is an AI-driven, localized Quality of Service (QoS) traffic shaper. It is designed to dismantle algorithmic doomscrolling (TikTok, YouTube Shorts, Reels) at the transport layer. 

Instead of relying on easily bypassed UI blockers or binary DNS blackholes, ZeroFlow utilizes a Man-in-the-Middle (`mitmproxy`) architecture paired with a Random Forest Machine Learning classifier. It analyzes the mathematical geometry of encrypted HTTPS flows in real-time. When the network signature of an infinite-scroll feed is detected, the proxy autonomously injects artificial packet latency, mathematically ruining the dopamine loop through pure network friction.

## Important Settings

### Python Virtual Environment
ZeroFlow operates at the network layer and requires a strictly isolated, modern Python environment to prevent dependency conflicts with system-level packages. 
* **Requirement:** Python 3.9 or higher (Do not use legacy Python 3.7, it will break `markupsafe` and `jinja2`).
* **Setup:**
  ```powershell
  python -m venv venv
  .\venv\Scripts\activate

### 2. Cryptographic Trust (CRITICAL)
Because ZeroFlow intercepts encrypted TLS 1.3 traffic, the host operating system will flag it as a hostile attack unless the proxy's Root Certificate is explicitly trusted.

1. Run `mitmdump` once in your terminal to generate the cryptographic keys, then stop it (`Ctrl+C`).
2. Press `Win + R` and open `%USERPROFILE%\.mitmproxy`.
3. Double-click `mitmproxy-ca-cert.cer`.
4. Click **Install Certificate** -> **Local Machine**.
5. Place it strictly in the **Trusted Root Certification Authorities** store.
*(Failure to execute this step will result in global `ERR_CERT_AUTHORITY_INVALID` browser errors).*

### 3. Proxy Routing
To route host traffic into the ZeroFlow interceptor, hijack the Windows network adapter:

1. Open Windows **Proxy settings**.
2. Under "Manual proxy setup", turn the proxy **ON**.
3. Set IP address to `127.0.0.1` and Port to `8080`.
*(Remember to turn this OFF when ZeroFlow is not running, or the host machine will lose internet access).*

## How to Use It

### Phase 1: One-Time Initialization (Capture & Train)
Before ZeroFlow can operate, it must learn your specific network baseline. You only need to run this sequence once.

1. Turn **ON** the Windows manual proxy (`127.0.0.1:8080`).
2. **Capture Focus:** Run `mitmdump -w focus.mpy`. Perform 15 minutes of deep work. Stop the script (`Ctrl+C`).
3. **Capture Target:** Run `mitmdump -w doomscroll.mpy`. Perform 15 minutes of aggressive scrolling. Stop the script (`Ctrl+C`).
4. **Compile the AI:**
   ```powershell
   .\venv\Scripts\activate
   python extractor.py
   python train_model.py

### Phase 2: Daily Operations (Engaging the Interceptor)
When you sit down to work, execute this two-step launch sequence:

**1. Route the Traffic:**
* Open Windows **Proxy settings**.
* Turn the manual proxy **ON** (`127.0.0.1:8080`).

**2. Arm the Proxy:**
```powershell
.\venv\Scripts\activate
mitmdump -s interceptor.py