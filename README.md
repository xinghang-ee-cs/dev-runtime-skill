# AI Development Runtime Skills

[English](README.md) | [简体中文](README.zh-CN.md)

A project-neutral set of Agent Skills for planning, implementation, testing, and code inspection. The repository contains reusable governance only; project-specific commands, credentials, paths, and environment facts stay in the target project.

## Quick install

Install once per user with the current installer and Python 3.10+. Clients that support `~/.agents/skills/` share these Skills across projects.

```bash
python scripts/runtime-skills.py install --release latest
python "$HOME/.agents/.runtime-skills/runtime-skills.py" verify
```

Use `install --channel prerelease` for public previews. Omitting `--skill` selects every Skill in that release. See the [desktop and plugin guide](distribution/INSTALL.md) for additional clients.

Before writing project data for the first time, run the following from that project. Skip initialization for read-only work.

```bash
python "$HOME/.agents/.runtime-skills/runtime-skills.py" init-project --project .
```

The installer keeps the Skills, update tool and lock in your user directory. Each project owns its environment, preferences, plans, phase records, reports and evidence. Git ignores `.runtime/` by default. Repeat `--artifact "relative/path"` for additional generated files. Use a trailing slash for a dedicated output directory. Keep source, tests, unrelated files and existing tracking intact.

### Uninstall old project copies

Verify your user installation first. Run the first command from the old project to preview changes. Run the second to apply them.

```bash
python "$HOME/.agents/.runtime-skills/runtime-skills.py" uninstall-project --project .
python "$HOME/.agents/.runtime-skills/runtime-skills.py" uninstall-project --project . --apply
```

Removal covers verified managed Skills, the project sync script and its lock. It preserves other Skills, user installations, project instructions, source and Runtime data. Missing locks leave files untouched. Active phases, local changes and unsafe paths block removal. Removing previously tracked copies produces visible Git deletions. The tool never stages or commits them.

## Start in one sentence

After installation, send this in the target project:

```text
Use the Skills to start the first development phase for me.
```

Only the selected directories under `skills/` are installable Skill packages. This repository's `AGENTS.md` is its own governance source, not a file to copy into target projects. A target project may keep its existing instruction file; installation does not require creating one. `src/`, `public/`, `package*.json`, `astro.config.mjs`, `tsconfig.json`, and the documentation deployment workflow belong to this repository's Astro/Starlight documentation site and must not be copied into a target project. The version in `package.json` belongs to the documentation site and is not a Skill version.

## Available skills

| Skill | Use it for | Boundary |
| --- | --- | --- |
| [`project-environment`](skills/project-environment/SKILL.md) | Inspect the project, local machine and explicitly selected servers. | Shared facts under `.runtime/project-environment/`. No deployment. |
| [`ui-ux-implementation`](skills/ui-ux-implementation/SKILL.md) | Design and implement pages, components and interactions. | Standalone or required alongside managed UI tasks. |
| [`user-interaction-profile`](skills/user-interaction-profile/SKILL.md) | Adapt explanations to the user’s stated experience and communication preferences. | Optional. Store only requested preferences locally. Never grants execution permission. |
| [`planning-layer-runtime`](skills/planning-layer-runtime/SKILL.md) | Discover requirements, freeze an execution baseline, produce handoffs, and govern whether a defect can bypass Planning. | Does not write production code or execute tests; Fast Lane never edits the original 00–15. |
| [`long-task-orchestrator`](skills/long-task-orchestrator/SKILL.md) | Implement one or more approved tasks or an exact Bugfix Case patch. | Does not perform manual acceptance or absorb contract changes. |
| [`testing-layer-runtime`](skills/testing-layer-runtime/SKILL.md) | Manage phase acceptance plus Bugfix verification, production retest, and post-release similar-defect review. | Does not change business code or approve production release. |
| [`ai-code-inspection`](skills/ai-code-inspection/SKILL.md) | Route ten review/diagnosis scenarios and create the durable Bug Contract for a managed Fast Lane. | In the four-Skill flow, Long—not inspection—implements the patch. It is not a release or security gate. |

The normal delivery chain is:

```text
planning-layer-runtime
  -> approved handoff
  -> long-task-orchestrator
  -> ready_for_local_test
  -> testing-layer-runtime
  -> the target project's release/security process
```

`ai-code-inspection` is independent and can be used for focused review, diagnosis, confirmed repair, requirement-completeness review, audit, refactor assessment, merge readiness, hotfix closure, or standards governance.

After the planning baseline is frozen, accepted requirement or contract changes use an append-only Change Set and an incremental handoff. Long executes only the selected queues, and Testing classifies findings before routing them; neither stage reopens or reruns the whole phase by default.

Confirmed implementation defects whose existing contract is still valid use the v1.1 Bugfix Fast Lane instead of a new phase:

```text
Issue + ai-code-inspection Bug Contract
  -> append-only bugfix-case/v1 under the originating phase
  -> long-task-orchestrator exact patch
  -> testing-layer-runtime targeted verification
  -> PR/CI/merge/deploy + original production retest
  -> post-release similar-defect verification
  -> close the Case and Issue
```

The originating 00–15 documents stay read-only. `deployed` and `original_bug_production_verified` are not closure states: Testing must resume the persisted `post_release_similar_defect_verification` action, and a newly found sibling defect receives its own Bug ID, Issue, and Case.

## Versions and automatic synchronization

The repository has two version levels: a GitHub Release identifies one bundle snapshot, while each Skill has its own SemVer in [`skills-manifest.json`](skills-manifest.json). The manifest's release channel distinguishes prerelease evaluation bundles from jointly validated stable bundles. Neither the README nor `SKILL.md` is a version source.

Use [`skills-manifest.json`](skills-manifest.json) for the current bundle, per-Skill versions, and release channel. The system-risk testing update is available in the stable Release selected by `latest`. Testing owns integration, online runtime and deployment verification, while Long implements the requested tests, CI bindings and fixes. See [system risk testing](skills/testing-layer-runtime/references/07-system-risk-testing.md) for the coverage gate and existing-Runtime migration.

The shared installation uses `~/.agents/runtime-skills.lock.json` and `~/.agents/.runtime-skills/runtime-skills.py`. Run the following once before first use in each session.

```bash
python "$HOME/.agents/.runtime-skills/runtime-skills.py" sync
```

With sync tool 0.2.0+, use `python "$HOME/.agents/.runtime-skills/runtime-skills.py" channel --set prerelease` to follow public previews. Use `stable` for stable releases or `pinned` for local verification only. Older locks default to `stable`. Updates run when `sync` is invoked.

Compatible patch updates are applied automatically by default. Minor and major updates are reported for confirmation. GitHub publicly exposes only the newest patch Release and tag within each `MAJOR.MINOR` series; superseded Release records are retained as drafts, while older `MAJOR.MINOR` series remain public for staged rollout. Local modifications or destination drift stop replacement. Pin an active phase so Planning, Long, and Testing keep using the same rules, then unpin after the phase closes.

See [Versioning and updates](src/content/docs/reference/versioning-and-updates.md) for the full command and release policy.

### Release tags and a copy-ready Skill + Runtime migration prompt

GitHub Release tags use `vMAJOR.MINOR.PATCH`. The manifest records versions and the release channel. Use `latest` to follow stable releases. Previews require explicit selection. Superseded patches become drafts and lose their public tags. Other series remain public for staged rollout. Check `~/.agents/runtime-skills.lock.json` for the shared installation or the project lock for isolated copies.

Updating Skill files does not upgrade Runtime state already created inside a project. The `v1.0.0` forward ledgers and validation receipts remain the compatibility boundary for unfinished pre-1.0 phases. v1.1 adds Bugfix Cases without rewriting closed historical phases: new confirmed defects create `bugfix-case/v1` alongside the originating phase, while existing 00–15 files remain untouched.

Use the following prompt for a legacy project migration and any unfinished Runtime state. For routine user updates, run `sync` as shown above.

```text
Adopt or update Runtime Skills in the current project.

Source repository: https://github.com/xinghang-ee-cs/dev-runtime-skill
Target Release: latest stable, unless I explicitly provide a vMAJOR.MINOR.PATCH tag.

Take responsibility for the workflow from inspection through verification. Treat the current project root as the only target; do not ask me to move or edit files manually.

1. Check the shared installation and lock under ~/.agents first. Inspect the current project's runtime-skills.lock.json, .runtime-skills/runtime-skills.py, AGENTS.md, CLAUDE.md and existing Skill directories. Prefer the user installation. Identify the effective version, platforms, local Git changes and active phase pins. Do not scan unrelated projects.
2. If the lock file exists, treat this as a managed installation even when the project-local synchronization entry point or a managed copy is missing. When the entry point is healthy, first run verify and remote status, then run diff against the requested Release. When it is missing or verify reports drift, use a temporary trusted copy of the tool from the locked/requested Release to diagnose it; do not reclassify the project as an unmanaged installation or repair it without approval. Apply a compatible patch through sync. For a minor or major change, summarize the affected Release, Skill versions, added/modified/removed files, and compatibility impact, then wait for my explicit confirmation before running update with the required --allow level. Never silently bypass an active phase pin: normally defer the update; when the requested major update is specifically needed to migrate an unfinished legacy Runtime, offer one controlled transition for explicit confirmation—record the old lock/pin and Runtime sources, unpin with the tool, perform the approved update and steps 7–10, then pin the active phase to the new bundle again. If I do not approve that transition, leave everything pinned and unchanged.
3. If Runtime Skill directories exist without a lock file, treat them as unmanaged legacy copies. Obtain the requested stable Release from the source repository in a temporary location. Infer the exact existing Skill names and destination roots without adding or removing Skills. Run the install command once without --overwrite-local-changes so the tool reports the incoming additions, modifications, and removals. Show that comparison and wait for my explicit approval before rerunning with --overwrite-local-changes to adopt the Release, create runtime-skills.lock.json, and install .runtime-skills/runtime-skills.py.
4. If neither a managed installation nor legacy Runtime Skill copies exist, treat it as a first installation. Determine the Agent platform from the current execution platform, project instruction files, and existing platform directories; do not ask me to choose a platform. Ask only for a Skill selection that cannot be determined from the request or current project, then proceed directly with the repository's installation flow.
5. Preserve all project-specific instructions. Do not create instruction files solely for Runtime Skills. Reuse equivalent instructions; if routing is missing, update only one existing instruction file used by the current platform, using the bounded, marker-delimited block described below. Never copy this repository's full AGENTS.md, replace project instructions, or append duplicates. Never silently overwrite local Skill changes, mix copies from different Releases, downgrade a Skill, expose credentials, modify business code, run database migrations, deploy, commit, or push.
6. After an approved Skill migration or update, run verify. Report the previous Release and Skill versions -> installed Release and Skill versions, the exact destinations, lock-file state, phase-pin state, merged instruction files, and any unresolved drift or decisions. If remote access is unavailable, say so and distinguish local verification from a successful latest-version check.
7. After Skill verification, inspect only the current project's Planning, Long, and Testing state locations referenced by the project instructions, handoffs, and active phase. Classify each phase as: no Runtime state, closed historical state, unfinished legacy state, or already-current state. Never rewrite a closed historical phase merely to make it match the new schema.
8. For every unfinished pre-1.0 legacy phase, preserve its confirmed source-of-truth documents, requirement pool, user profile, interaction/event history, task facts, findings, and evidence as read-only migration sources. Do not fabricate a forward-state history or mutate old failed/blocked evidence into passed. Use the newly installed Skill's recovery/entry procedure to create a fresh current-version Runtime epoch from those sources; only an already-current Runtime may resume or open a new forward cycle. Retain traceability to the legacy location, and ask only about facts that remain genuinely unknown; do not ask the user to repeat already recorded answers.
9. Rebuild only the current contracts required by the installed Skills. Planning must restore persisted discovery, and requirement-pool state and reference the shared environment profile. Reuse a known deployment identity unless the user declared a move, and migrate only sanitized project-process extrema/anomaly summaries rather than raw logs. For persistence, unchanged reuse must cite the real schema; created or changed storage must confirm every physical unit, field, key, constraint, index, and relation while forbidding extra tables. Planning must also validate applicable UI/UX contracts and prove every before-Long prerequisite. Long must declare project_root_ref, complete source_roots, a current Required Validation Matrix, and one machine_execution probe per success postcondition; treat the phase as the formal validation closure, enter the forward workflow in order, and rerun every current required item through run-long-validation.sh or run-long-validation.ps1 so each passed result cites a new machine-execution receipt. Testing may inherit only a currently valid Long readiness receipt, must bind reused validations to their source receipt/evidence hashes, and must rebuild the applicable local/cloud/release state and deployment identity through forward transitions. Treat legacy pass/ready/accepted labels as historical claims until the current validator proves them; never skip directly to a ready or final state.
10. Run every applicable validator from the newly installed Skill directories; if step 2 temporarily removed an active phase pin, restore that pin to the new bundle before stopping. Then report: migrated and untouched phase paths, the new Runtime epoch/cycle, preserved legacy sources, regenerated contracts/receipts, rerun checks and outcomes, final pin state, unresolved blockers, and the exact next permitted action. Do not start feature implementation, manual acceptance, deployment, database migration, commit, or push unless I separately requested it.
```

For an exact managed update, the synchronization commands accept a public Release tag directly. Superseded patch records are drafts and their tags are removed, so they cannot be selected; choose the newest patch in that `MAJOR.MINOR` series. Moving from a pre-1.0 Release requires explicit `update --allow major`; `sync` will report it but will not silently cross that boundary. Do not use a tag that has not been published as a GitHub Release.

## Optional project installation for legacy clients

Pass `--project` only for an explicitly requested project copy. Repeat `--destination` for multiple clients. Git ignores the installation lock, sync tool and individual managed Skill directories by default. Existing managed projects can continue using `python .runtime-skills/runtime-skills.py sync --project .` with their own lock.

```bash
python scripts/runtime-skills.py install --release latest --project /path/to/project --skill planning-layer-runtime --destination .agents/skills --destination .claude/skills
```

Installation never creates project instruction files. Preserve existing instructions. If needed, maintain one block delimited by `<!-- runtime-skills:begin -->` and `<!-- runtime-skills:end -->` in an existing file used by the client, with up to 10 non-empty lines and 1,200 characters. Skip unchanged blocks. See [Installation and project setup](src/content/docs/tutorials/getting-started.md).

## Use the skills

Use natural language or invoke the skill explicitly where the agent supports it. Codex exposes skills through `/skills` or `$skill-name`; Claude Code uses `/skill-name`; Copilot selects skills from the request and the skill description.

```text
Use planning-layer-runtime to plan this feature. Do not implement it yet.

Use long-task-orchestrator to execute the approved planning handoff.

Use testing-layer-runtime to take over the current testing handoff.

Use ai-code-inspection to review the current Git changes, read-only, in one run.

Use ai-code-inspection to perform a full read-only audit of this project.
```

After installation, first ask the agent to list the loaded project instructions and installed skills. If a skill is missing, verify the directory name, the complete `SKILL.md` path, and restart or open a new agent session when the platform requires rediscovery.

The repository does not provide production release approval or enterprise security acceptance. Those remain the responsibility of the target project's own process.
