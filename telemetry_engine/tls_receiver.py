#!/usr/bin/env python3
import os
import gzip
import json
import uuid
import subprocess
from datetime import datetime
from flask import Flask, request, jsonify

app = Flask(__name__)
REPORT_DIR = "/var/log/tls_reports"
os.makedirs(REPORT_DIR, exist_ok=True)

def trigger_docker_rag_ingestion():
    docker_cmd = [
        "docker", "run", "--rm",
        "--name", f"rag_ingest_{uuid.uuid4().hex[:4]}",
        "--add-host=host.docker.internal:host-gateway",
        "-e", "CHROMA_HOST=host.docker.internal",
        "-v", f"{REPORT_DIR}:/var/log/tls_reports:ro",
        "mta-sts-rag-ingest"
    ]
    try:
        subprocess.Popen(docker_cmd)
        print("[*] Background Docker RAG ingestion task triggered.")
    except Exception as e:
        print(f"[!] Failed to launch Docker RAG worker: {str(e)}")

@app.route('/.well-known/tls-rpt', methods=['POST'])
@app.route('/wellknown/tls-rpt', methods=['POST'])
def receive_tls_report():
    try:
        data = request.data
        if request.headers.get('Content-Encoding') == 'gzip' or data[:2] == b'\x1f\x8b':
            try:
                data = gzip.decompress(data)
            except Exception as e:
                return jsonify({"status": "error", "message": f"Decompression failed: {str(e)}"}), 400

        try:
            report_json = json.loads(data.decode('utf-8'))
        except json.JSONDecodeError:
            return jsonify({"status": "error", "message": "Invalid JSON format"}), 400

        if "organization-name" not in report_json and "policies" not in report_json:
            return jsonify({"status": "error", "message": "Missing required TLS-RPT fields"}), 422

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        unique_id = uuid.uuid4().hex[:6]
        org_name = report_json.get("organization-name", "unknown_org").replace(" ", "_")
        filename = f"{timestamp}_{org_name}_{unique_id}.json"
        file_path = os.path.join(REPORT_DIR, filename)

        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(report_json, f, indent=4)

        trigger_docker_rag_ingestion()
        return jsonify({"status": "success", "message": "TLS Report accepted", "file": filename}), 200

    except Exception as e:
        return jsonify({"status": "error", "message": f"Server error: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=80, debug=False)
