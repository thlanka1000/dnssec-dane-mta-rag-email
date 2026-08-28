#!/usr/bin/env python3

def calculate_eetsf(controls: dict, vulnerabilities: dict) -> dict:
    WEIGHTS = {
        "dnssec_enabled": 20,
        "valid_rrsig": 10,
        "dane_tlsa_configured": 20,
        "starttls_mandatory": 10,
        "valid_leaf_certificate": 10,
        "modern_cipher_suite": 10,
        "spf_published": 5,
        "dkim_active": 5,
        "dmarc_enforced": 5,
        "mta_sts_enforce": 5
    }

    PENALTIES = {
        "open_smtp_relay": 60,
        "unsigned_dns_with_tlsa": 50,
        "tlsa_hash_mismatch": 40,
        "expired_tls_certificate": 30,
        "deprecated_protocol_or_cipher": 20
    }

    positive_score = sum(WEIGHTS[k] for k, active in controls.items() if active and k in WEIGHTS)
    penalty_score = sum(PENALTIES[k] for k, active in vulnerabilities.items() if active and k in PENALTIES)

    raw_trust_score = positive_score - penalty_score
    final_score = max(0, min(100, raw_trust_score))

    if final_score >= 90:
        classification = "Highly Trusted"
        posture = "Optimal zero-trust transport active."
    elif final_score >= 70:
        classification = "Secure"
        posture = "Robust encryption active with minor omissions."
    elif final_score >= 50:
        classification = "Moderate Risk"
        posture = "Opportunistic TLS; lacks DNSSEC/DANE pinning."
    elif final_score >= 30:
        classification = "High Risk"
        posture = "Severe configuration issues; deprecated ciphers or expired certs."
    else:
        classification = "Critical Vulnerability"
        posture = "Active breach/misconfiguration: open relay or cleartext fallback."

    return {
        "trust_score": final_score,
        "classification": classification,
        "posture": posture
    }

if __name__ == "__main__":
    sample_controls = {
        "dnssec_enabled": True, "valid_rrsig": True, "dane_tlsa_configured": True,
        "starttls_mandatory": True, "valid_leaf_certificate": True, "modern_cipher_suite": True,
        "spf_published": True, "dkim_active": True, "dmarc_enforced": True, "mta_sts_enforce": True
    }
    sample_vulns = {"tlsa_hash_mismatch": False, "open_smtp_relay": False}

    res = calculate_eetsf(sample_controls, sample_vulns)
    print(f"EETSF Score: {res['trust_score']} / 100 [{res['classification']}] - {res['posture']}")
