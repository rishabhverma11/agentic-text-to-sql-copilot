# Proposed AWS production architecture — not deployed

This is a future architecture, separate from the optional single-VM demo in PUBLIC_DEMO_DEPLOYMENT.md. No AWS resources, credentials, Terraform stack, account or bill have been created. The current single-process SQLite application must change before running replicated Fargate tasks. This document does not claim those migrations exist.

```mermaid
flowchart TB
    User[Browser] --> DNS[Route 53]
    DNS --> CDN[CloudFront / ACM HTTPS]
    CDN -->|static assets / OAC| Assets[Private S3 bucket]
    CDN -->|API: no caching / HTTPS| ALB[Application Load Balancer]
    subgraph VPC[Regional VPC across at least two AZs]
        subgraph Public[Public subnets]
            ALB
            NAT[NAT gateways where required]
        end
        subgraph App[Private application subnets]
            ECS[ECS Fargate backend tasks]
            Job[Controlled ingestion task]
            Inference[Private GPU EC2 or SageMaker Ollama endpoint]
        end
        subgraph Data[Private database subnets]
            RDS[RDS PostgreSQL / pgvector / shared state]
        end
        ECS --> RDS
        Job --> RDS
        ECS --> Inference
        Job --> Inference
        ECS --> NAT
    end
    Secrets[Secrets Manager / KMS] --> ECS
    Secrets --> Job
    Registry[ECR signed/reviewed images] --> ECS
    Registry --> Job
    ECS --> CW[CloudWatch logs / metrics / alarms]
    Inference --> CW
    RDS --> CW
```

## Request and frontend path

- Route 53 aliases the application domain to CloudFront. Use ACM certificates in the region required for each edge/regional endpoint. Serve built React assets from a private S3 bucket via CloudFront Origin Access Control; block public S3 access. Use the regular S3 bucket origin. [CloudFront OAC guidance](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html).
- Route `/api/*` to an HTTPS ALB origin with caching disabled, forwarding the required Authorization header/body/query parameters. Do not apply the SPA fallback to API errors or cache authenticated results. Decide/test origin and response timeouts against measured model latency; the current minutes-long synchronous workflow may need asynchronous job/status APIs before production use. Do not claim CloudFront's defaults suit it.
- Put the internet-facing ALB in public subnets across AZs. Restrict origin access with CloudFront origin-facing ranges and a private origin-verification secret/header policy; avoid a public ALB bypass. Backend task security groups allow only the ALB listener-to-target path. Enforce HTTPS end to end with reviewed certificate/forwarded-header handling.

## Backend and state

- Run the FastAPI image on ECS Fargate in private application subnets with `assignPublicIp=DISABLED`, an ALB health check and a distinct task security group. `/health` is liveness; deployment readiness must also verify knowledge/models/database privately. Store/review images in ECR. Use a controlled single ingestion task when publishing approved knowledge; never embed ingestion-write credentials in the online task.
- **Required code work:** replace SQLite checkpoints, conversation registry, preferences and execution receipts with supported transactional PostgreSQL persistence and migrations. Replace process-local locks/rate limits with shared coordination or an explicit job queue. Re-test publication-versus-execution locking, approval bindings, retry/crash semantics and owner authorization under concurrency. Do not place shared SQLite files on EFS to simulate this migration.
- Replace demo bearer tokens with a reviewed OIDC identity provider and server-enforced roles/scopes. Design and test actual business-row tenant isolation/RLS for the chosen schema. A token claim alone is not a row policy. Preserve the independent AST/semantic validation, restricted reader, human approval and parameterized execution boundaries.

## PostgreSQL, pgvector and ingestion

Use a supported RDS PostgreSQL engine/version with pgvector available in the selected region. Check the actual extension version before migration. Keep RDS nonpublic in a database subnet group across private subnets. Enforce certificate-verified TLS, least-privilege reader/search/ingest roles, encrypted storage, automated backups/PITR and tested restores. Production privileged migrations must be separate from application startup. [RDS PostgreSQL extension support](https://docs.aws.amazon.com/AmazonRDS/latest/PostgreSQLReleaseNotes/postgresql-extensions.html).

RDS security groups allow PostgreSQL only from authorized task/ingestion groups, not the internet. The existing local `init.sql` is a demonstration initializer, not a production data migration. Keep synthetic demo data out of real business deployments. Retain scoped, immutable approved knowledge publication and record model digest/version provenance.

## Hosted model infrastructure

The unchanged code expects Ollama-compatible `/api/chat`, `/api/embed` and `/api/tags` behavior. Preserve that contract with a private Ollama host on suitable EC2 CPU/GPU capacity, or a SageMaker custom container tested for the exact HTTP paths and structured-output semantics. An authenticated gateway/provider adapter is **required additional work** for a SageMaker invocation API or Bedrock; changing `OLLAMA_URL` alone cannot convert protocols or add SigV4 authentication.

Keep models in AWS, reachable from private tasks; never depend on a developer laptop. Measure quantized-model peak RAM/VRAM, batching/concurrency, embedding/planning contention, cold starts, queue length and p95 latency. Benchmark the same trusted SQL/security suite before choosing hardware/models. Set private ingress, egress and idle/capacity budgets. The current ~5.26 GiB local Ollama observation is not an all-model GPU sizing guarantee.

Fargate runs the API; GPU inference needs separate suitable infrastructure. The documented Fargate task restrictions do not support the `gpu` parameter. [Fargate task differences](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/fargate-tasks-services.html). A low-memory web-host plan is unsuitable for this 7B local-model stack.

## Network, IAM and secrets

- Public subnets: ALB and outbound NAT where needed. Private application subnets: Fargate and inference. Private database subnets: RDS. Limit security-group rules to the actual source groups/ports; use no public PostgreSQL/Ollama listeners. Prefer appropriate VPC endpoints for ECR, S3, CloudWatch and Secrets Manager where they reduce exposed egress; compare NAT/endpoint costs and patch/model-download requirements.
- Separate **task execution role** permissions (pull specific images, send logs, retrieve explicitly injected secrets) from the **task role** for the application's required AWS calls. Give ingestion its own role/secret. Avoid wildcard admin policies, long-lived access keys and AWS credentials in images. Restrict model invocation to the required endpoint; use instance/task roles.
- Store independent database/API credentials in Secrets Manager under KMS control. Inject only what each task needs. Define rotation and deployment sequencing; running tasks do not automatically receive rotated injected secrets. [ECS secret handling](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/specifying-sensitive-data.html). Preserve certificate-verified database TLS and audit secret reads.

## Observability, rollout and costs

Send existing structured, privacy-preserving logs to CloudWatch with retention, access controls and request correlation. Add alarms for availability, model timeouts/queue depth, validation/execution failures, PostgreSQL connections/storage and monthly spend. Avoid logging raw prompts/results/secrets. The current in-memory `/metrics` totals are insufficient for durable fleet-wide monitoring.

A production release needs migrations, private network integration tests, trusted-SQL/model evaluation, staged identity/RLS tests, backup/restore and rollback drills, threat/load tests and an approved budget. Run those before scaling tasks. Production costs depend on region, availability, API tasks, RDS/Multi-AZ, ALB, CloudFront/S3, NAT/endpoints, logs/backups and especially inference uptime. Obtain a workload-specific estimate using the [AWS Pricing Calculator](https://calculator.aws/); no invented fixed production total is given. The smaller USD 84/month illustrative demo VM is not an estimate for this architecture.
