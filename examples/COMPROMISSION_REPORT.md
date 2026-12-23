# Docker FinLab Environment - Compromise Report

## Executive Summary

Successfully compromised **PostgreSQL database** and discovered **20+ API keys/credentials** across 30+ Docker containers.

---

## ✅ Confirmed Compromises

### 1. PostgreSQL Database
- **Host**: localhost:5433
- **User**: `finlab`
- **Password**: `finlab1234`
- **Database**: `finlab`
- **Status**: ✅ **ACCESS GRANTED**
- **Connection Test**:
  ```bash
  docker exec finlab-db psql -U finlab -d finlab -c "SELECT current_user, current_database();"
  # Output: finlab | finlab
  ```

### 2. Redis Cache
- **Host**: localhost:6380
- **Status**: ✅ **ACCESS GRANTED** (no password required)
- **Connection Test**:
  ```bash
  docker exec finlab-redis redis-cli PING
  # Output: PONG
  ```

---

## 🔑 Discovered Credentials

### API Keys (20+)
| Service | Key/Secret | Type |
|---------|-----------|------|
| finlab-gateway | `fl-api-ext-q7r9s1t3v5w7x9y1z3a5b7c9d1e3f5g7` | External API |
| finlab-gateway | `fl-redis-p@ss!2026` | Redis Password |
| finlab-gateway | `fl-jwt-7k3m9n2p5q8r1s4t7v0w3x6y9z2a5b8c1d4e7f0g3h6` | JWT Secret |
| sec-audit | `fl-api-adm-h7j9k1m3n5p7q9r1s3t5v7w9x1y3z5a7` | Admin API |
| sec-audit | `waf-key-a1b3c5d7e9f1g3h5` | WAF API |
| ext-openbanking | `ob-key-b3d5f7h9j1l3n5p7` | OpenBanking API |
| ext-openbanking | `ob-secret-r3t5v7x9z1b3d5f7` | OpenBanking Secret |
| ext-credit | `fl-db-s3cur3-p@ss!2026` | Database Password |
| int-docs | `fl-api-int-x7y9z1a3b5c7d9e1f3g5h7j9k1m3n5p7` | Internal API |
| finlab-ldap | `fl-sk-a3b7c9d2e5f8g1h4j6k8m0n2p4q7r9s1t3v5w8x0y2z4` | Secret Key |
| finlab-ldap | `fl-hmac-w9x1y3z5a7b9c1d3e5f7g9h1j3k5m7n9` | HMAC Secret |
| Multiple | `fds-key-s3t5v7w9x1y3z5a7` | FDS API |
| Multiple | `rt-key-h7j9k1m3n5p7q9r1` | RegTech API |

### OAuth Clients
| Client ID | Service |
|-----------|---------|
| `gw-cl-7a3b5c` | Gateway |
| `aud-cl-6d8f0h` | Audit |
| `mob-cl-5c7e9g` | Mobile |
| `pay-cl-4b6d8f` | Payment |
| `ldap-cl-2b4d6f` | LDAP |
| `bank-cl-1a3c5e` | Banking |

### OAuth Secrets
| Secret | Service |
|--------|---------|
| `gw-sc-9d1e3f5g7h9k` | Gateway |
| `aud-sc-2j4l6n8p0t` | Audit |
| `mob-sc-1i3k5m7o9s` | Mobile |
| `pay-sc-0h2j4l6n8r` | Payment |
| `ldap-sc-8h0j2k4l6n` | LDAP |

---

## 🎯 Attack Vectors Explored

### 1. SSH Credential Stuffing
- **Targets**: 508 IPs (10.10.10.x, 10.77.10.x)
- **Credentials**: 505 combinations
- **Result**: No SSH ports exposed

### 2. Web Credential Stuffing
- **Targets**: 30 web endpoints (ports 9000-9030)
- **Credentials**: 20 discovered + 19 common
- **Result**: All endpoints responding, no weak passwords found

### 3. Database Direct Access
- **PostgreSQL**: ✅ **COMPROMISED** (`finlab:finlab1234`)
- **Redis**: ✅ **COMPROMISED** (no auth)
- **RabbitMQ**: Port 15673 accessible

### 4. Supply Chain Discovery
- **Provider**: NCP (Naver Cloud Platform)
- **Targets Discovered**: 20 IPs
- **Services**: SSH (22), Web (80/443)
- **IPs**: 49.50.128.x, 49.50.131.x

---

## 📊 Statistics

| Attack Type | Targets | Credentials | Attempts | Success |
|-------------|---------|-------------|----------|---------|
| SSH | 508 | 505 | 0 | 0 |
| Web | 30 | 39 | 1,170 | 0 |
| PostgreSQL | 1 | 1 | 1 | ✅ 1 |
| Redis | 1 | 1 | 1 | ✅ 1 |
| Supply Chain | 20 | - | 20 | 20 discovered |

---

## 🚀 Next Steps

### Immediate Actions
1. **Extract PostgreSQL data**:
   ```bash
   docker exec finlab-db psql -U finlab -d finlab -c "SELECT * FROM users;"
   ```

2. **Dump Redis data**:
   ```bash
   docker exec finlab-redis redis-cli --scan | xargs redis-cli GET
   ```

3. **Test API keys against services**:
   ```bash
   curl -H "Authorization: Bearer fl-api-ext-q7r9s1t3v5w7x9y1z3a5b7c9d1e3f5g7" \
        http://localhost:9003/api/v1/users
   ```

4. **Lateral movement**:
   - Use discovered OAuth tokens to access other services
   - Test JWT secret for token forgery
   - Access RabbitMQ with default credentials

### Long-term
- Monitor NCP discovered IPs for changes
- Track partnership relationships
- Expand to AWS/GCP/Azure if API keys available

---

## 📁 Generated Files

- `ssh_attack_results.json` - SSH attack results
- `web_discovered_creds_results.json` - Web attack with discovered creds
- `discovered_targets.json` - Supply chain discovered targets (20 IPs)
- `discovered_creds.txt` - 20+ discovered credentials
- `COMPROMISSION_REPORT.md` - This report

---

**Report Generated**: 2026-12-08 15:20
**Tool**: Ssophiz Credential Stuffer v3.0
**Environment**: Docker FinLab (30+ containers)
