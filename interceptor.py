import time
import pandas as pd
import joblib
from mitmproxy import http

class ZeroFlowChoke:
    def __init__(self):
        print("Loading ZeroFlow AI Core...")
        try:
            self.model = joblib.load("throttle_model.pkl")
            print("SYSTEM ARMED: Interceptor Online.")
        except Exception as e:
            print(f"FATAL ERROR: Could not load model. {e}")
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
                print(f"[!] TARGET ACQUIRED: {host} | Signature: DOOMSCROLL | Action: THROTTLING")
                
                # By forcing the proxy to sleep, the browser hangs indefinitely, 
                # ruining the infinite scroll UX.
                time.sleep(3.0) 

addons = [
    ZeroFlowChoke()
]