from typing import List, Dict, Any 
import os
from dotenv import load_dotenv
import requests

load_dotenv()

def run_code_jdoodle(
    script: str,
    language: str = "python3",
    version_index: str = "3",
    stdin: str = "",
    compile_only: bool = False,
) -> Dict[str, Any]:
    url = "https://api.jdoodle.com/v1/execute"

    payload = {
        "clientId": os.getenv("JDOODLE_CLIENT_ID"),
        "clientSecret": os.getenv("JDOODLE_CLIENT_SECRET"),
        "script": script,
        "stdin": stdin,
        "language": language,
        "versionIndex": version_index,
        "compileOnly": compile_only,
    }

    # Basic validation (avoid sending None keys)
    if not payload["clientId"] or not payload["clientSecret"]:
        return {"error": "missing_credentials", "message": "Set JDOODLE_CLIENT_ID and JDOODLE_CLIENT_SECRET."}

    try:
        r = requests.post(url, json=payload, timeout=30)
        r.raise_for_status()
        result=r.json()
        print(result)
        return result
    except requests.RequestException as e:
        return {"error": "request_failed", "message": str(e)}
    