#!/usr/bin/env python3
import os
import glob
import json
import chromadb
from sentence_transformers import SentenceTransformer

REPORT_DIR = "/var/log/tls_reports"
CHROMA_HOST = os.getenv("CHROMA_HOST", "172.17.0.1")
CHROMA_PORT = int(os.getenv("CHROMA_PORT", 8000))

def load_json_reports():
    json_files = glob.glob(os.path.join(REPORT_DIR, "*.json"))
    documents = []
    for file_path in json_files:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                filename = os.path.basename(file_path)
                doc_type = data.get("document_type", "tls_rpt_report")
                org_name = data.get("organization-name", "MTA-STS_Lab")
                
                documents.append({
                    "id": filename,
                    "text": f"Filename: {filename}\nType: {doc_type}\nContent:\n{json.dumps(data, indent=2)}",
                    "metadata": {
                        "filename": filename,
                        "document_type": doc_type,
                        "organization": str(org_name)
                    }
                })
        except Exception as e:
            print(f"[!] Error parsing {file_path}: {e}")
    return documents

def main():
    print(f"[*] Connecting to ChromaDB Container at {CHROMA_HOST}:{CHROMA_PORT}...")
    client = chromadb.HttpClient(host=CHROMA_HOST, port=CHROMA_PORT)
    collection = client.get_or_create_collection(
        name="mta_sts_telemetry",
        metadata={"hnsw:space": "cosine"}
    )

    docs = load_json_reports()
    if not docs:
        print("[!] No JSON documents found in /var/log/tls_reports to ingest.")
        return

    print(f"[+] Found {len(docs)} JSON documents. Generating embeddings...")
    model = SentenceTransformer('all-MiniLM-L6-v2')

    ids = [d["id"] for d in docs]
    texts = [d["text"] for d in docs]
    metadatas = [d["metadata"] for d in docs]
    embeddings = model.encode(texts).tolist()

    collection.upsert(
        ids=ids,
        embeddings=embeddings,
        documents=texts,
        metadatas=metadatas
    )
    print(f"[✓] Successfully ingested {len(docs)} documents into ChromaDB container!")

if __name__ == "__main__":
    main()
