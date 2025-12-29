import os
from datetime import datetime

class Log:
    @staticmethod
    def save_log(username: str, flow_values: list[float]):
        # Ensure the directory exists
        sessions_dir = "project_root/data/sessions"
        os.makedirs(sessions_dir, exist_ok=True)

        # Create timestamped filename
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = os.path.join(sessions_dir, f"logfile_{username}_{timestamp}.txt")

        # Always create a fresh log file with a timestamp
        with open(filename, "w", encoding="utf-8") as file:
            file.write(str(flow_values))

        # Also update a "latest.txt" for quick access
        latest_file = os.path.join(sessions_dir, f"logfile_{username}_latest.txt")
        with open(latest_file, "w", encoding="utf-8") as file:
            file.write(str(flow_values))
