import os
import yaml
import pandas as pd
from queue import Queue
import time


class LogCollector:
    def __init__(self, config_path="config.yaml"):
        """Initialize with config file specifying log paths."""
        self.config = self.load_config(config_path)
        self.log_queue = Queue()
        self.log_file = self.config.get("logs", [{}])[0].get(
            "path", "/tmp/nginx_access.log")

    def load_config(self, config_path):
        """Load YAML config with log sources."""
        with open(config_path, 'r') as file:
            return yaml.safe_load(file)

    def collect_logs(self):
        """Read logs from file and add to queue."""
        try:
            with open(self.log_file, 'r') as f:
                for line in f:
                    self.log_queue.put(line.strip())
        except FileNotFoundError:
            print(f"Log file {self.log_file} not found. Creating dummy data.")
            self.log_queue.put(
                "127.0.0.1 - - [07/Sep/2025:16:41:00] \"GET /cart HTTP/1.1\" 200")

    def process_logs(self):
        """Process logs into structured format (e.g., for server later)."""
        logs = []
        while not self.log_queue.empty():
            log = self.log_queue.get()
            # Simple parsing: split Nginx log into fields
            parts = log.split()
            if len(parts) >= 7:
                logs.append({
                    "ip": parts[0],
                    "timestamp": parts[3].lstrip('[') + " " + parts[4].rstrip(']'),
                    "method": parts[5].lstrip('"'),
                    "path": parts[6],
                    "status": parts[8]
                })
        return pd.DataFrame(logs)

    def run(self):
        """Main loop to collect and process logs."""
        while True:
            self.collect_logs()
            df = self.process_logs()
            if not df.empty:
                print("Collected logs:", df.to_dict('records'))
                # Save to file for server module later
                df.to_json("logs.json", orient="records", lines=True)
            time.sleep(5)  # Poll every 5 seconds


if __name__ == "__main__":
    collector = LogCollector()
    collector.run()
