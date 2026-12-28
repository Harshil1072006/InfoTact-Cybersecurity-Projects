# Architecture and trust boundaries

## Current local application

```mermaid
flowchart LR
  B[Local API client] --> N[Nginx optional loopback proxy]
  B --> A[Express API loopback binding]
  N --> A
  A --> V[Helmet / CORS / rate limiting / validation]
  V --> T[Access-token verification and role checks]
  T --> R[Auth / product / cart / order routes]
  R --> S[In-memory store]
  R --> P[Shared integer-cent pricing]
  R --> L[Structured application logs]
```

Registration creates customer accounts only. Protected routes distinguish refresh and access credentials. Order access is owner-scoped except defined administrative roles. Payment is simulated; persistence and authorization provisioning remain incomplete. The local observability demo is isolated from the app network; scanner artifacts are not automatically ingested.

## CI gate flow

```mermaid
flowchart TD
  C[Revision] --> Q[Lint / Jest / dependency audit]
  C --> S[SAST]
  C --> I[IaC validation and Checkov]
  Q --> G[Trivy filesystem and image scans]
  S --> G
  I --> G
  G --> D[Disposable API / local ZAP baseline]
  Q --> E[Job summary and evidence]
  S --> E
  I --> E
  G --> E
  D --> E
  F[Manual negative fixtures] --> F2[Separate scanner reports]
```

Cloud deployment is deliberately out of scope for these local verification results. The Terraform reference proposes a public TLS ALB/WAF, private EC2 and private RDS; networking egress, KMS service policies, runtime bootstrap, database integration, secrets, IAM, state management and cost controls require acceptance testing before a deployment decision. Apply nothing to AWS from this repository without a reviewed plan, approved account and budget.
