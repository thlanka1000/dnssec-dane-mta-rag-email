# Enterprise Email Security with DNSSEC, DANE, MTA-STS, and AI-Driven Fault Identification

![License](https://img.shields.io/badge/License-MIT-blue.svg)
![Python](https://img.shields.io/badge/Python-3.10%2B-brightgreen.svg)
![Docker](https://img.shields.io/badge/Docker-Microservices-blue.svg)
![Proxmox](https://img.shields.io/badge/Proxmox-VE-orange.svg)

## 📌 Project Overview
This repository contains the full implementation of an enterprise-grade secure mail transport architecture integrated with an automated **AI-driven Retrieval-Augmented Generation (RAG) diagnostic engine** and the **Enterprise Email Trust Scoring Framework (EETSF)**.

By combining **DNSSEC**, **DANE (RFC 7672)**, **MTA-STS (RFC 8461)**, and **TLS-RPT (RFC 8460)**, this system eliminates cleartext SMTP delivery fallback and prevents active Man-in-the-Middle (MITM) attacks such as **STRIPTLS**, DNS cache poisoning, and rogue CA certificate injection.

## 🏗 System Architecture & Topology

              +----------------------------------------------+
              |           Proxmox VE (192.168.1.50)           |
              +----------------------------------------------+
                                     |
 +-------------------+---------------+---------------+-------------------+
 |                   |                               |                   |
+----+----+        +-----+-----+                   +-----+-----+       +-----+-----+
| VM 101  |        |  VM 102   |                   |  VM 103   |       |VM 105/206 |
| DNS Hub |        |Sender MTA |                   |ReceiverMTA|       | AI Engine |
| .202    |        |  .203     |                   |   .204    |       |   .206    |
+----+----+        +-----+-----+                   +-----+-----+       +-----+-----+
|                   |                               |                   |
| Technitium Auth   | Postfix + Mailcow             | Mailcow MX        | Flask TLS-RPT (:80)
| Technitium Recon  | DANE Policy (dane)            | TLSA Endpoint     | ChromaDB (:8000)
| MITM Proxy        | TLS-RPT Client                | HTTPS Policy      | Open WebUI (:3000)

### Virtual Machine Topology
| VM ID | IP Address | Hostname / Role | Subsystem Components |
|---|---|---|---|
| **VM 100** | `192.168.1.201` | Management Node | Proxmox VE Gateway & Hypervisor Management |
| **VM 101** | `192.168.1.202` | DNS Hub | Technitium Auth (`.210`), Recon (`.215`), MITM Proxy (`.220`) |
| **VM 102** | `192.168.1.203` | `mail.sender.thilanka` | Mailcow Postfix Outbound MTA, DANE Enforcer |
| **VM 103** | `192.168.1.204` | `mail.receiver.thilanka` | Mailcow Inbound Target MX, TLSA Record Target |
| **VM 104** | `192.168.1.205` | Attacker Node | Scapy STRIPTLS Proxy & Rogue Certificate Injector |
| **VM 105/206** | `192.168.1.206` | AI Diagnostic Engine | Flask Telemetry, ChromaDB, Sentence-Transformers, Open WebUI |

---

## ⚡ Key Features

1. **Zero-Trust Transport Encryption**: Mandates DANE TLSA validation (`3 1 1` / `3 0 1`) backed by DNSSEC signatures (Algorithm 13 ECDSA Curve P-256).
2. **Automated Telemetry Harvesting**: Asynchronous Flask daemon receiving RFC 8460 Gzip/JSON payloads over HTTPS.
3. **AI Diagnostic RAG Pipeline**: Ingests multi-node logs into a containerized **ChromaDB** vector database using `all-MiniLM-L6-v2` embeddings (384D) and provides grounded remediation instructions via **Open WebUI**.
4. **Enterprise Email Trust Scoring Framework (EETSF)**: Dynamic quantitative algorithm bounding transport security posture within $T \in [0, 100]$.

---

## 📜 Citation & Author Information
**Author**: R M T D K Rajapaksha (ID: K2558912)  
**Degree**: MSc in Network and Information Security, Kingston University London  
**Supervisor**: Mr. B.K. Liyanage  
**Date**: August 26, 2026  
