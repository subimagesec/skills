# Subimage skills

Agent skills marketplace for [Subimage](https://subimage.io), the cloud-native security platform. The same `SKILL.md` files work in Claude Code, Codex, Cursor, and other clients that support Agent Skills.

Two plugins ship from this repo:

- **`subimage-setup`**: onboarding recipes for cloud and SaaS data sources (AWS, GCP, Azure, GitHub, Kubernetes outpost). Terraform / CloudFormation / Helm / aws-cli / gcloud / az / gh paths. Designed to run inside an IaC or scripts repo.
- **`subimage`**: operator workflows over the Subimage MCP server (triage findings, investigate CVEs, trace package origin, review attack paths, audit Subimage coverage, build Cypher queries against the graph). Designed to run alongside an authenticated Subimage tenant.

The two are independent; install whichever your workflow needs.

## Install

### Claude Code

```bash
claude plugin marketplace add subimagesec/skills
claude plugin install subimage-setup@subimage
claude plugin install subimage@subimage
```

The `subimage` plugin was called `subimage-mcp` before 0.3.0. The marketplace maps the old name to the new one, so Claude Code moves an existing `subimage-mcp` install to `subimage` after `claude plugin marketplace update subimage`. If the old install stays, switch by hand. These commands use user scope; if you installed at project or local scope, pass that same `--scope` to both:

```bash
claude plugin uninstall subimage-mcp@subimage
claude plugin install subimage@subimage
```

### Codex

```bash
codex plugin marketplace add subimagesec/skills
codex
```

Then run `/plugins`, select **Subimage Skills**, and install `subimage-setup` and/or `subimage`.

If you installed `subimage` as `subimage-mcp` before 0.3.0, Codex keeps the old plugin enabled next to the new one. Refresh the marketplace, remove the old plugin, and add the new one:

```bash
codex plugin marketplace upgrade subimage
codex plugin remove subimage-mcp@subimage
codex plugin add subimage@subimage
```

### Cursor

Open **Preferences** -> **Cursor Settings** -> **Rules, Skills, Subagents**, then choose **New** -> **Import from GitHub/GitLab** and enter:

```text
https://github.com/subimagesec/skills
```

Cursor imports the repo's Agent Skills and lists them under **Agent Decides**.

No `.mdc` file is required. Cursor Agent Skills use `SKILL.md`; `.mdc` files are for Cursor rules.

### Other Agent Skills clients

```bash
npx skills add subimagesec/skills
```

After install, skills are namespaced under their plugin:

```text
/subimage-setup:connect-aws
/subimage-setup:connect-gcp
/subimage-setup:connect-azure
/subimage-setup:connect-kubernetes-outpost
/subimage-setup:connect-github
/subimage-setup:connect-declarative-schema

/subimage:triage-new-findings
/subimage:investigate-cve
/subimage:investigate-package
/subimage:investigate-iam
/subimage:investigate-container
/subimage:investigate-ip
/subimage:investigate-public-exposure
/subimage:review-attack-path
/subimage:improve-subimage-coverage
/subimage:inventory-via-cypher
/subimage:signals-via-cypher
/subimage:build-cypher-query
/subimage:create-custom-rule
/subimage:identify-iac-repositories
```

Most are **model-invocable**: the agent picks them up automatically from the description when the user phrasing matches. You can also call any of them by name as a slash command.

## Prerequisites

`subimage` skills run against the Subimage MCP server: https://docs.subimage.io/docs/agents/connect_via_mcp

`subimage-setup` skills run anywhere a shell or IaC repo lives; no tenant connection is required to generate the IaC code (only to verify it afterwards).

## Repository layout

```text
.agents/
  plugins/
    marketplace.json              # Codex marketplace catalog
.claude-plugin/
  marketplace.json               # marketplace catalog
plugins/
  subimage-setup/
    .codex-plugin/plugin.json    # Codex plugin manifest
    .claude-plugin/plugin.json   # plugin manifest
    skills/
      connect-aws/SKILL.md
      connect-gcp/SKILL.md
      connect-azure/SKILL.md
      connect-kubernetes-outpost/SKILL.md
      connect-github/SKILL.md
      connect-declarative-schema/SKILL.md
  subimage/
    .codex-plugin/plugin.json
    .claude-plugin/plugin.json
    skills/
      triage-new-findings/SKILL.md
      investigate-cve/SKILL.md
      investigate-package/SKILL.md
      investigate-iam/SKILL.md
      investigate-container/SKILL.md
      investigate-ip/SKILL.md
      investigate-public-exposure/SKILL.md
      review-attack-path/SKILL.md
      improve-subimage-coverage/SKILL.md
      inventory-via-cypher/SKILL.md
      signals-via-cypher/SKILL.md
      build-cypher-query/SKILL.md
      create-custom-rule/SKILL.md
      identify-iac-repositories/SKILL.md
```

## Contributing

Each `SKILL.md` follows the [Agent Skills standard](https://agentskills.io), with Claude Code and Codex plugin manifests layered on top for native installs. When adding or editing a skill:

- Read the [skill creation best practices](https://agentskills.io/skill-creation/best-practices), the companion [description optimization guide](https://agentskills.io/skill-creation/optimizing-descriptions), the [Codex skills docs](https://developers.openai.com/codex/skills), and the [Cursor Agent Skills docs](https://cursor.com/docs/skills).
- Frontmatter requires `name` (matches the directory) and `description` (when-to-trigger sentence with concrete user-typed phrasings).
- Body sections we use across all skills: **What this does**, **When to use** (✅/❌), **Required inputs** (with explicit ask-the-user phrasing), **Prerequisites**, **Gotchas** (setup skills) or **Anti-patterns** (usage skills), **Workflow**, **Output**, **Verification**, **References**.
- Never paste a literal `{{...}}` placeholder. Use `<NAMED_VAR>` and instruct the agent to ask the user for the value if it is not yet known.
- No em-dashes (`—`) in any markdown. Use `:`, `;`, `,`, or parentheses.
- Stay under the 500-line / 5,000-token soft limit per `SKILL.md`. If a skill exceeds it, split detailed reference material into a `references/` subdirectory and tell the agent when to load it.
- Keep `plugins/subimage` free of install steps, shell commands, package manager names, settings or credentials file names, and web addresses outside its `README.md`. The Claude plugin directory refuses a version that has them, and `scripts/check_directory_text.py` fails CI first.
- Bump the plugin `version` in every manifest (`plugins/<plugin>/.{claude,codex,cursor}-plugin/plugin.json` and `.claude-plugin/marketplace.json` plus `.cursor-plugin/marketplace.json`; the Codex catalog at `.agents/plugins/marketplace.json` has no version) when you change a plugin's skills. Clients cache installed plugins by version, so existing installs never see an edit that ships under the old one.

## License

MIT. See [LICENSE](./LICENSE).

## Links

- Project home: https://subimage.io
- Public reference catalog: https://skills.subimage.io
- Subimage MCP docs: https://docs.subimage.io/docs/agents/connect_via_mcp
- Codex plugin docs: https://developers.openai.com/codex/plugins/build
- Cursor Agent Skills docs: https://cursor.com/docs/skills
