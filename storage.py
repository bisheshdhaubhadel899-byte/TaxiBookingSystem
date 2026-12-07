import json
import os
import time


class Storage:
    def __init__(self, folder):
        self.folder = folder
        os.makedirs(folder, exist_ok=True)

    def path(self, filename):
        return os.path.join(self.folder, filename)

    def exists(self, filename):
        return os.path.exists(self.path(filename))

    def load(self, filename, default):
        if not self.exists(filename):
            return default
        try:
            with open(self.path(filename), "r", encoding="utf-8") as file:
                return json.load(file)
        except (json.JSONDecodeError, OSError):
            print("Warning: could not read " + filename + ", starting with empty data.")
            return default

    def save(self, filename, data):
        temp_path = self.path(filename + ".tmp")
        with open(temp_path, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)
        for attempt in range(5):
            try:
                os.replace(temp_path, self.path(filename))
                return
            except PermissionError:
                time.sleep(0.2)
        os.replace(temp_path, self.path(filename))
