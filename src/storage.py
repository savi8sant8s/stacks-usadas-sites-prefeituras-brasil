import csv
import json
import os
from typing import Dict, Any, List

class StorageManager:
    def __init__(self, output_dir: str = "data", clean: bool = True):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)
        
        self.csv_path = os.path.join(self.output_dir, "prefeituras_tech.csv")
        self.json_path = os.path.join(self.output_dir, "prefeituras_tech.json")
        
        if clean and os.path.exists(self.csv_path):
            os.remove(self.csv_path)
            
        self._init_csv()

    def _init_csv(self):
        if not os.path.exists(self.csv_path):
            with open(self.csv_path, mode="w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow([
                    "ibge_id", "name", "state_uf", "state_name",
                    "domain_found", "status_code", "cms",
                    "languages", "servers", "frontend", "error"
                ])

    def save_incremental(self, record: Dict[str, Any]):
        row = [
            record["ibge_id"],
            record["name"],
            record["state_uf"],
            record["state_name"],
            record["domain_found"] or "",
            record["status_code"] or "",
            ";".join(record["cms"]),
            ";".join(record["languages"]),
            ";".join(record["servers"]),
            ";".join(record["frontend"]),
            record["error"] or ""
        ]
        
        with open(self.csv_path, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(row)

    def save_all_json(self, records: List[Dict[str, Any]]):
        with open(self.json_path, mode="w", encoding="utf-8") as f:
            json.dump(records, f, ensure_ascii=False, indent=2)
