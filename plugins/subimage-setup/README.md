# subimage-setup

Onboarding recipes for [Subimage](https://subimage.io) data sources from your IaC or CLI environment. Each skill walks the agent through deploying the credentials and IAM Subimage needs to inventory a cloud or SaaS account.

## Install

### Claude Code

```bash
claude plugin marketplace add subimagesec/skills
claude plugin install subimage-setup@subimage
```

### Codex

```bash
codex plugin marketplace add subimagesec/skills
codex
```

Then run `/plugins`, select **Subimage Skills**, and install `subimage-setup`.

### Cursor

Open **Preferences** -> **Cursor Settings** -> **Rules, Skills, Subagents**, then choose **New** -> **Import from GitHub/GitLab** and enter `https://github.com/subimagesec/skills`.

## Skills

| Skill | What it does |
|---|---|
| [`subimage-setup:connect-aws`](./skills/connect-aws/SKILL.md) | Deploy `SubImageScanRole` via CloudFormation StackSet, Terraform, or `aws-cli`. |
| [`subimage-setup:connect-gcp`](./skills/connect-gcp/SKILL.md) | Create GCP WIF principal bindings, or fall back to a service account key when WIF is not possible. |
| [`subimage-setup:connect-azure`](./skills/connect-azure/SKILL.md) | Create a service principal with `Reader` on subscriptions or a Management Group via Terraform or `az`. |
| [`subimage-setup:connect-kubernetes-outpost`](./skills/connect-kubernetes-outpost/SKILL.md) | Deploy the Subimage Outpost (Helm or Docker) so Subimage can reach private APIs (private Kubernetes clusters, on-prem Jamf, etc.). |
| [`subimage-setup:connect-github`](./skills/connect-github/SKILL.md) | Install the Subimage GitHub App, or wire a PAT for GitHub Enterprise Server. |
| [`subimage-setup:connect-declarative-schema`](./skills/connect-declarative-schema/SKILL.md) | Bring custom context (service catalogs, ownership, CMDB) into the graph: JSONL data, YAML schema, and S3 or GCS plumbing. |

## Prerequisites

None on the Subimage side: these skills generate the IaC / CLI artifacts; they do not require an authenticated Subimage tenant connection. To **verify** the result after deploying, install [`subimage-mcp`](../subimage-mcp/) and run `subimageListModules` against your tenant.

## Conventions

Every skill follows the same shape:

1. **Required inputs**: the agent asks the user for tenant slug, account ids, etc. It never invents values or pastes literal `{{...}}` placeholders.
2. **Gotchas**: environment-specific facts that defy reasonable assumptions (StackSet skipping the management account, Helm-vs-Docker `?ephemeral=true` quirk, Reader-vs-Entra split, etc.).
3. **Multiple paths** when several deployment styles are valid; the recommended path is marked.
4. **Verification**: a concrete CLI check the user can run before declaring the skill done.
