# subimage

Operator workflows over the [Subimage](https://subimage.io) MCP server. Each skill orchestrates a multi-tool flow: findings triage, CVE deep dive, package origin, attack-path review, IAM / container / IP investigations, coverage audit, Cypher query authoring, custom rule authoring.

## Install

### Claude Code

```bash
claude plugin marketplace add subimagesec/skills
claude plugin install subimage@subimage
```

This plugin was called `subimage-mcp` before 0.3.0. The marketplace maps the old name to the new one, so Claude Code moves an existing `subimage-mcp` install to `subimage` after `claude plugin marketplace update subimage`. If the old install stays, switch by hand. These commands use user scope; if you installed at project or local scope, pass that same `--scope` to both:

```bash
claude plugin uninstall subimage-mcp@subimage
claude plugin install subimage@subimage
```

### Codex

```bash
codex plugin marketplace add subimagesec/skills
codex
```

Then run `/plugins`, select **Subimage Skills**, and install `subimage`.

If you installed it as `subimage-mcp` before 0.3.0, Codex keeps the old plugin enabled next to the new one. Refresh the marketplace, remove the old plugin, and add the new one:

```bash
codex plugin marketplace upgrade subimage
codex plugin remove subimage-mcp@subimage
codex plugin add subimage@subimage
```

### Cursor

Open **Preferences** -> **Cursor Settings** -> **Rules, Skills, Subagents**, then choose **New** -> **Import from GitHub/GitLab** and enter `https://github.com/subimagesec/skills`.

## Skills

| Skill | What it does |
|---|---|
| [`subimage:triage-new-findings`](./skills/triage-new-findings/SKILL.md) | Findings digest grouped by tag/theme (rules listed directly), with recommended next steps. |
| [`subimage:investigate-cve`](./skills/investigate-cve/SKILL.md) | Full impact, EPSS/KEV context, and fixability for a specific CVE, with opt-in internet enrichment and a pivot to attack-path exploration. |
| [`subimage:investigate-package`](./skills/investigate-package/SKILL.md) | Trace a package from issue/CVE to image layer, classify base-image versus app origin, and assess runtime reachability. |
| [`subimage:investigate-iam`](./skills/investigate-iam/SKILL.md) | IAM privilege audit: admin-equivalent identities, assume-role / cross-account trust chains, and PermissionSet effective permissions. |
| [`subimage:investigate-container`](./skills/investigate-container/SKILL.md) | Image provenance, Kubernetes/EKS cluster exposure, and EKS node-count reconciliation (three modes). |
| [`subimage:investigate-ip`](./skills/investigate-ip/SKILL.md) | Resolve IP/domain ownership across cloud resources, trace the DNS chain, and attribute public IPs (ASN/geo/VPN-proxy-Tor) via `subimageEnrichIp`. |
| [`subimage:investigate-public-exposure`](./skills/investigate-public-exposure/SKILL.md) | Explain why a resource is public or internet-exposed, including CloudFront/S3 versus direct bucket policy causes. |
| [`subimage:review-attack-path`](./skills/review-attack-path/SKILL.md) | Walk an attack path step by step, identify the most sensitive impacted assets, hunt for n+1 extensions, propose the fastest fix. |
| [`subimage:improve-subimage-coverage`](./skills/improve-subimage-coverage/SKILL.md) | Scan the current repo for providers, cross-reference with `subimageListModules`, then list rules with findings and surface the top actionable ones grouped by tag. |
| [`subimage:inventory-via-cypher`](./skills/inventory-via-cypher/SKILL.md) | Answer a flat resource-inventory question (list, count, filter, sort, breakdown) with one Cypher query: on the resource type's ontology label for a generic category, covering every provider, or on the provider-native label when the user names a specific product such as RDS, EKS, or a security tool's findings (SentinelOne, GuardDuty). Products not covered by its tables require one schema lookup. |
| [`subimage:signals-via-cypher`](./skills/signals-via-cypher/SKILL.md) | Answer a findings, compliance, vulnerability, package, or attack-path question with one Cypher query on the `:Signal` nodes that hold them, instead of the consolidated read tools. |
| [`subimage:build-cypher-query`](./skills/build-cypher-query/SKILL.md) | Construct a verified Cypher query against the Subimage Neo4j graph by exploring the schema, reusing model queries, and validating with bounded probes. |
| [`subimage:create-custom-rule`](./skills/create-custom-rule/SKILL.md) | Design a tenant-local custom Cypher rule from what its findings should drive, validate it against the live tenant graph, and save it with `subimageCreateCustomRule`, or fix and update an existing one with `subimageUpdateCustomRule`. |
| [`subimage:identify-iac-repositories`](./skills/identify-iac-repositories/SKILL.md) | Identify and rank the repositories that manage Infrastructure as Code, gated on enabled modules, grouped by confidence, and saved to memory on confirmation. |

## What it runs and connects to

- **One remote MCP server:** `https://app.subimage.io/mcp` over streamable HTTP, declared in [`mcp/claude.json`](./mcp/claude.json). The plugin has no hooks or bundled scripts.
- **Sign-in is OAuth in the browser.** The plugin stores no token and forwards no environment variables or local credentials to the server.
- **Local reads are limited to the current repo.** `improve-subimage-coverage` reads Terraform, Kubernetes, and package manifests in the working directory to detect providers, and `investigate-package` searches its manifests, lockfiles, and Dockerfiles. Neither reads home-directory CLI config or credentials.
- **Other skills use the MCP server.** `investigate-cve` may also use the client's web search and page fetch tools, when it has them, for optional public-advisory enrichment (NVD, vendor advisories, exploit trackers).
- Privacy policy: https://www.subimage.io/trust/privacy/

## MCP server

This plugin ships the Subimage MCP server config (`https://app.subimage.io/mcp`, streamable HTTP), so installing it wires the server into your client automatically. On first use your browser opens for OAuth; only users added to your Subimage tenant on the Team settings page can authenticate. No token is stored in the plugin. See [connect via MCP](https://docs.subimage.io/docs/agents/connect_via_mcp) for manual setup and machine-to-machine tokens.

The `subimageReadMe` MCP tool injects the global tool-selection guide into the conversation on first call; these skills layer recipe-style multi-tool flows on top of it.

## Conventions

Every skill follows the same shape:

1. **Required inputs**: the agent asks the user for the CVE id, asset id, framework slug, etc. It never invents values.
2. **Anti-patterns**: behaviors the agent will gravitate toward but should not (markdown tables on tool data, auto-pivoting without consent, walking 5+ paths in one response).
3. **Output template**: a markdown skeleton so multiple invocations produce comparable artifacts.
4. **Hand-off hooks**: skills explicitly chain into siblings (CVE -> attack path, coverage -> setup) and tell the user when to switch.
