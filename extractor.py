import os
import pandas as pd
from mitmproxy import io
from mitmproxy.exceptions import FlowReadException
# --- ANSI Color Codes for Pyto Console ---
class UI:
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    MAGENTA = '\033[95m'
    BOLD = '\033[1m'
    ITALIC = '\033[3m'
    RESET = '\033[0m'
    
def extract_features(file_path, label):
    features = []
    
    if not os.path.exists(file_path):
        print(f"ERROR: {file_path} not found.")
        return features

    with open(file_path, "rb") as logfile:
        freader = io.FlowReader(logfile)
        try:
            for flow in freader.stream():
                # We only care about HTTP flows that have a request AND a response
                if flow.request and flow.response:
                    
                    # THE FIX: Drop incomplete flows severed by Ctrl+C
                    if flow.response.timestamp_end is None or flow.request.timestamp_start is None:
                        continue
                        
                    # 1. Flow Duration (seconds)
                    duration = flow.response.timestamp_end - flow.request.timestamp_start
                    
                    # 2. Total Bytes Uploaded
                    bytes_up = len(flow.request.content) if flow.request.content else 0
                    
                    # 3. Total Bytes Downloaded
                    bytes_down = len(flow.response.content) if flow.response.content else 0
                    
                    # Filter out tiny telemetry pings (we want actual content flows)
                    if bytes_down < 5000:
                        continue

                    features.append({
                        "duration": duration,
                        "bytes_up": bytes_up,
                        "bytes_down": bytes_down,
                        "byte_ratio": bytes_down / (bytes_up + 1), # +1 avoids division by zero
                        "label": label
                    })
        except FlowReadException as e:
            print(f"Flow file corrupted: {e}")
            
    return features

print("Parsing Focus Baseline...")
focus_data = extract_features("focus.mpy", 0)

print("Parsing Doomscroll Baseline...")
doom_data = extract_features("doomscroll.mpy", 1)

# Combine and export
all_data = focus_data + doom_data
if len(all_data) > 0:
    df = pd.DataFrame(all_data)
    df.to_csv("network_dataset.csv", index=False)
    print(f"SUCCESS: Extracted {len(df)} fully formed flows to network_dataset.csv")
else:
    print("FAILED: No valid flows extracted. Your captures might be too short.")