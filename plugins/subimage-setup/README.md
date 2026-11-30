# subimage-setup

Onboarding recipes for [Subimage](https://subimage.io) data sources from your IaC or CLI environment. Each skill walks the agent through creating the read-only access Subimage needs to inventory a cloud or SaaS account: an IAM role, a workload identity binding, a service principal, a GitHub App install, or an outpost.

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

## What it runs and connects to

- **No MCP server, hooks, or bundled scripts.** The plugin is Markdown skills only.
- **Commands run locally, under the user's own sign-in.** When the user approves, the agent runs the provider's own CLI (`aws`, `gcloud`, `az`, `gh`, `kubectl`, `helm`, `terraform`) in the user's shell. Those CLIs talk to the provider's API. The outpost path also pulls the Helm chart from `subimagesec.github.io` and the container image from `ghcr.io`. Most paths instead produce a Terraform, CloudFormation, or Helm file for the user to apply.
- **Credentials stay with the user.** The skills never read credential files, tokens, or environment variables, and never ask for a secret in the chat. Where a path creates or needs a secret, such as an Azure client secret, a GCP key in the fallback path, a GitHub token, or the outpost registration key, the user runs that step or puts the value in place themselves.
- **Nothing is sent to Subimage by the plugin.** The user enters the resulting identifiers (role ARN, client ID, project number) in the Subimage UI.

## Prerequisites

None on the Subimage side: these skills generate the IaC / CLI artifacts; they do not require an authenticated Subimage tenant connection. To **verify** the result after deploying, install [`subimage-mcp`](../subimage-mcp/) and run `subimageListModules` against your tenant.

## Conventions

Every skill follows the same shape:

1. **Required inputs**: the agent asks the user for tenant slug, account ids, etc. It never invents values or pastes literal `{{...}}` placeholders.
2. **Gotchas**: environment-specific facts that defy reasonable assumptions (StackSet skipping the management account, Helm-vs-Docker `?ephemeral=true` quirk, Reader-vs-Entra split, etc.).
3. **Multiple paths** when several deployment styles are valid; the recommended path is marked.
4. **Verification**: a concrete CLI check the user can run before declaring the skill done.
