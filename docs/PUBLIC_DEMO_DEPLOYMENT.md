# Optional public demo deployment

Prepared 2026-12-31. **No public server, domain, certificate or paid resource has been provisioned.** Local Docker remains the recommended Damco submission path. These instructions are a reviewable deployment option; running the public override opens ports and requires prior explicit approval.

## Recommendation and sizing

Use one Linux x86-64 VM with Docker Compose, running the same PostgreSQL, Ollama, FastAPI and nginx/React services. Add the optional Caddy gateway for automated HTTPS and source-IP restrictions. Keep one backend worker and one model request at a time. This preserves the actual local architecture and avoids a database/model-provider migration for a short demonstration.

The clean local run used 8 Docker vCPUs and 7.65 GiB available RAM; Ollama used about 5.26 GiB during a query. Model downloads were approximately 4.7 GB plus 274 MB. The first three measured question-to-approval workflows took 64.88, 100.83 and 64.22 seconds. These are laptop observations from LOCAL_SUBMISSION_REPORT.md, not VM benchmarks. A lower-vCPU/burstable host may be slower. Do not assume a cloud backend can reach laptop Ollama.

| Resource | Planning recommendation | Verification limit |
|---|---|---|
| CPU / RAM | 4 vCPU / 16 GB for a single invited reviewer; 8 vCPU if sustained CPU speed is needed | Inferred headroom, not a tested cloud capacity or throughput promise |
| Storage | At least 40 GB SSD free for images, models, build cache, database and logs | The small demo used much less business data; leave room for updates/backups |
| Models | Ollama in the VM's private Compose network and persistent volume | No laptop dependency; no model API exposed |
| Network | 80/443 to the gateway; SSH only from the administrator's IP | No PostgreSQL, Ollama, backend or frontend host ports |
| GPU | Optional future private model host if CPU latency is unacceptable | GPU configuration/performance has not been tested here |

A concrete example is the Linux/Unix **general-purpose Lightsail public-IPv4 bundle: 16 GB RAM, 4 vCPU, 320 GB SSD, 6 TB transfer, USD 84/month** on the official page checked on 2026-12-31. The 32 GB / 8 vCPU bundle is USD 164/month. These are advertised bundle ceilings, excluding taxes, domain, snapshots, excess transfer and other services; region/bundle availability and sustained CPU performance must be checked before buying. Set a billing budget. No free-tier eligibility is assumed. [Official Lightsail pricing](https://aws.amazon.com/lightsail/pricing/).

For one short demo, local Docker plus a recorded walkthrough avoids that bill entirely. The [AWS production architecture](AWS_PRODUCTION_ARCHITECTURE.md) is a separate, substantially more expensive future design.

## Deployment procedure after approval

1. Approve the repository/content review in SECURITY_REVIEW.md and the VM budget. Confirm `init.sql` and the approved knowledge contain only synthetic/permitted demonstration material. Never copy the laptop's `.env`, checkpoints, model cache or real business data to the demo.
2. Create the chosen Ubuntu Linux x86-64 VM manually, attach a stable public IP, and install Docker Engine/Compose using [Docker's official Ubuntu instructions](https://docs.docker.com/engine/install/ubuntu/). Configure the provider firewall to allow TCP 80/443 and restrict SSH to your own IP. Do not open 5432, 15432, 11434, 8000, 8080 or Caddy's admin port 2019. Review Docker's host-firewall behavior; published ports can bypass some host firewall rules, so use the provider firewall as well.
3. Point your domain's A record to the VM. Add AAAA only if IPv6 actually works and has equivalent firewall rules. Caddy needs correct DNS, reachable 80/443 and persistent writable certificate storage for [automatic HTTPS](https://caddyserver.com/docs/automatic-https).
4. Clone the approved repository on the VM and generate fresh credentials:

```bash
git clone YOUR_REPOSITORY_URL agentic-text-to-sql-copilot
cd agentic-text-to-sql-copilot
docker compose --env-file .env.example --profile tools run --rm --no-deps --user "$(id -u):$(id -g)" setup
chmod 600 .env
```

5. Edit `.env` privately. Set `DEMO_DOMAIN` to the actual DNS hostname without scheme/path, and `DEMO_ALLOWED_CIDRS` to space-separated administrator/reviewer **public source IP CIDRs**. The supplied loopback value denies all remote reviewers. Never use `0.0.0.0/0` or `::/0`. Keep `LEDGER_APP_TOKEN` private and deliver it to the one invited reviewer through an agreed private channel. Do not put it in the frontend build, a URL, GitHub or screenshots. Keep `RAG_RERANK=false` initially.
6. Validate the complete merge and start:

```bash
docker compose -f compose.yaml -f compose.local.yaml -f compose.public.yaml config --quiet
docker compose -f compose.yaml -f compose.local.yaml -f compose.public.yaml up --build -d
docker compose -f compose.yaml -f compose.local.yaml -f compose.public.yaml ps -a
```

The file order is required: public mode builds on Docker-only mode. It removes the localhost frontend port, adds only 80/443, keeps PostgreSQL/Ollama internal, and persists gateway certificates/configuration. Long-running services restart unless stopped and have bounded container logs. Initialization/model setup/approved ingestion use the same tested local dependencies. See `.env.example`, `compose.public.yaml`, `deploy/Caddyfile`.

7. Inspect gateway/model/ingestion/backend logs without copying sensitive material. From an allowed address visit `https://YOUR_DOMAIN`, enter the application token, and verify the five README questions, approval/rejection and authenticated readiness. Verify a different unlisted address receives **403**, invalid authentication receives **401**, HTTP redirects to HTTPS, and a real trusted certificate is served. Confirm the VM's actual exposed ports through provider/Docker inspection. These cloud/DNS/TLS tests remain **NOT VERIFIED** until the VM exists.

```bash
docker compose -f compose.yaml -f compose.local.yaml -f compose.public.yaml logs --tail 50 gateway model-setup ingest backend
docker compose -f compose.yaml -f compose.local.yaml -f compose.public.yaml stop
```

Use the same files/project directory to resume. Do not remove persistent volumes. Take encrypted PostgreSQL and stopped-backend SQLite backups before upgrades; test restoration privately. After the demonstration, revoke access and stop the stack; VM/storage/static-IP charges may continue until you deliberately remove the approved cloud resources. No automatic destructive cleanup command is supplied.

## Access and security limits

The gateway checks the actual socket peer, not an untrusted `X-Forwarded-For`. This design assumes a directly addressed VM: do not put a CDN/load balancer in front without redesigning/testing proxy trust. Never allow a shared NAT range just to bypass a 403 without understanding who gains access. The gateway's admin API remains loopback-only inside its container; it is not published. Access logs are not enabled; application logs keep the existing safe structured measurements.

The application token maps to one server-side owner. Sharing that token shares conversations and preferences. This is an **invite-only single-reviewer demonstration**, not an anonymous public service or enterprise login. PostgreSQL rows are shared synthetic data without tenant RLS. Use a fresh demo installation, revoke the token afterward, and avoid simultaneous reviewers. The existing private `LEDGER_USERS_FILE` mechanism can support distinct configured owners, but its production distribution/mounting is not added or claimed here.

Rate limiting/workflow locks remain local to one process. A public hostile-load deployment requires reviewed identity, capacity protection and monitoring beyond this gateway. Changing `.env` passwords does not rotate roles in an initialized PostgreSQL volume. Model tags/image tags can change upstream; record installed digests and repeat the verification before deploying an upgrade.

## Verification scope

The base Docker-only application was tested from a separate clean checkout with independent database/checkpoint/model volumes and genuine model downloads. The public override is separately checked for merged port/dependency settings, Caddy configuration validity and local HTTP allowlist/proxy behavior. See FINAL_SUBMISSION_REPORT.md for the actual results. A local HTTP smoke test does **not** prove public DNS, ACME issuance, TLS renewal, provider firewall behavior, Linux-host performance or production resilience.

To repeat those isolated gateway checks from a contributor environment with Python and Docker, run `python scripts/verify_public_config.py`. It uses only labeled temporary containers/network, a mock upstream, fixture authentication and no published host ports or application data. It does not start the public deployment.
