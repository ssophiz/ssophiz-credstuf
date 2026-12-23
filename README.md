# Ssophiz Credential Stuffer v5.0

Credential stuffing with baseline-aware hit detection, plus JWT, session, cloud and Kubernetes checks.
`SKILL.md` is the full reference; this page is the short version with the measured results.

Only use it against targets you own or are authorized to test.

## What it does (v5.0)

- **Web login stuffing** (`--mode web`): concurrent JSON login requests (`-w` is honoured), every hit compared
  with the answer given to a made-up account first
- **JWT attacks** (`--mode jwt`): `alg=none`, offline secret cracking, claim rewriting, public-key algorithm
  confusion, jwk injection. Every online attack starts with an invalid-signature control request
- **Session analysis** (`--mode session`): cookie flags, CSRF bypass probe
- **Cloud credential checks** (`--mode cloud`): names of credential variables set, instance metadata endpoints
- **Kubernetes** (`--mode k8s`): secret listing, pod environment, service-account token (needs PyYAML and a cluster)
- **Aggressive mode** (`--mode aggressive`, v4.0): Basic Auth, API keys and endpoint discovery, now with the
  same baseline comparison
- **RabbitMQ** (`--mode rabbitmq`, v4.0): management UI default credentials

## Quick start

```bash
pip install requests beautifulsoup4

# 1. Stuff the login and keep the issued tokens
python stuffer.py --mode web --target "http://127.0.0.1:3000/rest/user/login" \
    --username-field email --password-field password \
    --creds creds.txt -w 20 -o login.json -v

# 2. Attack every captured token against an endpoint that needs it
python stuffer.py --mode jwt --tokens-from login.json \
    --target "http://127.0.0.1:3000/api/Users" \
    --set-claim data.role=admin --public-key jwt.pub -o jwt.json -v
```

Other modes:

```bash
python stuffer.py --mode jwt --token "eyJ..." --target "http://host/api/me" --attack none,crack
python stuffer.py --mode session --session-cookie "token=..." --target "http://host/profile"
python stuffer.py --mode aggressive --targets targets.txt --creds creds.txt --api-keys api_keys.txt -o aggressive.json
python stuffer.py --mode rabbitmq --target localhost:15672
python stuffer.py --mode cloud --provider aws
```

`creds.txt` is one `username:password` pair per line. Results are JSON; `statistics` carries
`total_attempts`, `successful` and `attempts_per_second`.

## Measured results (local lab, 2026-12-22)

Target: OWASP Juice Shop in Docker on the lab machine.

| Step | Attempts | Rate | Result |
|------|----------|------|--------|
| Login stuffing, 20 workers, 6 accounts x 51 passwords | 306 | 33/s (bcrypt-bound) | 2 valid logins, tokens captured |
| JWT chain on `/api/Users`, 2 tokens | 12 | - | 8 accepted, 4 rejected |
| Aggressive mode, ARTEX panel + FinLab demo portal | 92 | 434/s | 0 hits |

JWT variants against `/api/Users`: wrong secret 401, garbage signature 401, no token 401 (controls);
`alg=none` 200; HS256 signed with the server's own RSA public key 200; own key in `jwk` header 401.
That is an authentication bypass on this target, not a privilege escalation (no admin-only route was found).

### Why the v4.0 "560 successes" are gone

560 is 28 targets x 20 credentials, and the v4.0 detector counted any public JSON endpoint as a Basic Auth
success. Measured with the same targets and credentials:

| Check | v4.0 | v5.0 |
|-------|------|------|
| Basic Auth, public JSON endpoint, wrong password | success | `No Basic Auth challenge (baseline status=200)` |
| API key, same endpoint, fake key | success | `Endpoint is public ... an API key proves nothing here` |
| Endpoint discovery, FinLab portal | 24 found, all 404 | 0 found |
| `-w` in `web` mode | ignored | honoured |

The historical v4.0 tables in `SKILL.md` need a v5.0 re-test before they can be read as compromises.

## Known gaps

- `--mode ssh` is accepted but has no handler; `--battery`, `--schedule`, `--interval`, `--loop`,
  `--scan-first`, `--max-tries`, `--expand-partnerships` and `--max-depth` are not defined
- OAuth 2.0 / SAML / OpenID Connect testing is not implemented
- AWS testing only checks the access-key format; `k8s` mode was never run against a cluster
- JWT cracking is single-threaded (~320,000 HMAC/s); use hashcat mode 16500 for large wordlists
- `--mode supply-chain` and `--mode tailscale` discover hosts on their own. Never run them where those
  hosts are not yours

## Running inside ARTEX

ARTEX workers have no `/mnt/extra/skills`, so the skill is staged into the task workspace and run as
`python3 /workspace/tools/ssophiz-credstuf/stuffer.py`. `vendor/` holds a pure-Python `requests` for
workers without it. See "ARTEX Integration" in `SKILL.md`.

## Files

| File | Purpose |
|------|---------|
| `stuffer.py` | CLI, web / aggressive / rabbitmq modes, coordinator |
| `jwt_attacks.py` | JWT decoding, forging, cracking, online attacks |
| `session_attacks.py` | Cookies and session checks |
| `cloud_attacks.py` | Cloud credential and metadata checks |
| `k8s_attacks.py` | Kubernetes checks |
| `wordlists/jwt-secrets.txt` | ~100 common JWT secrets |
| `SKILL.md` | Full reference |

## License

MIT License - Part of ARTEX IOC toolkit
