import time
import pandas as pd
import joblib
from mitmproxy import http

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

class ZeroFlowChoke:
    def __init__(self):
        print(f"{UI.CYAN}{UI.BOLD}---------------------------------------------------{UI.RESET}")
        print(f"{UI.CYAN}{UI.BOLD}Loading ZeroFlow AI Core...{UI.RESET}")
        print(f"{UI.CYAN}{UI.BOLD}---------------------------------------------------{UI.RESET}")
        print()
        try:
            self.model = joblib.load("throttle_model.pkl")
            print(f"{UI.GREEN}{UI.BOLD}---------------------------------------------------{UI.RESET}")
            print(f"{UI.GREEN}{UI.BOLD}SYSTEM ARMED: Interceptor Online.{UI.RESET}")
            print(f"{UI.GREEN}{UI.BOLD}---------------------------------------------------{UI.RESET}")
            print()
        except Exception as e:
            print(f"{UI.RED}{UI.BOLD}---------------------------------------------------{UI.RESET}")
            print(f"{UI.RED}{UI.BOLD}FATAL ERROR: Could not load model. {e}{UI.RESET}")
            print(f"{UI.RED}{UI.BOLD}---------------------------------------------------{UI.RESET}")
            print(f"{UI.YELLOW}{UI.ITALIC}SUGGESTION: Ensure throttle_model.pkl exists and is in the same directory as interceptor.py.{UI.RESET}")
            print()
            exit()

    def response(self, flow: http.HTTPFlow):
        """
        This hook triggers after the proxy receives the response from the server,
        but BEFORE it passes the data to the user's browser.
        """
        # Ensure the flow is complete enough to analyze
        if flow.request and flow.response and flow.response.timestamp_end and flow.request.timestamp_start:
            
            duration = flow.response.timestamp_end - flow.request.timestamp_start
            bytes_up = len(flow.request.content) if flow.request.content else 0
            bytes_down = len(flow.response.content) if flow.response.content else 0
            
            # Skip tiny background pings to save CPU cycles
            if bytes_down < 5000:
                return

            byte_ratio = bytes_down / (bytes_up + 1)

            # Format the live data exactly how the model was trained
            live_features = pd.DataFrame([{
                'duration': duration,
                'bytes_up': bytes_up,
                'bytes_down': bytes_down,
                'byte_ratio': byte_ratio
            }])

            # Execute Inference
            prediction = self.model.predict(live_features)[0]

            if prediction == 1:
                # THE WEAPON: Inject artificial friction.
                host = flow.request.host
                print(f"{UI.RED}{UI.BOLD}---------------------------------------------------{UI.RESET}")
                print(f"{UI.RED}{UI.BOLD}[!] TARGET ACQUIRED: {host} | Signature: DOOMSCROLL | Action: DELAYING{UI.RESET}")
                print(f"{UI.RED}{UI.BOLD}---------------------------------------------------{UI.RESET}")
                
                # By forcing the proxy to sleep, the browser hangs indefinitely, 
                # ruining the infinite scroll UX.
                time.sleep(3.0) 

addons = [
    ZeroFlowChoke()
]