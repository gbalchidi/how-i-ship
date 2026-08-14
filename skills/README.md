# Skills

Seven skills I invoke from Claude Code. To use one, copy its folder into
`~/.claude/skills/` and start a new session; Claude Code reads the frontmatter
and offers the skill when the description matches what you asked for.

| Skill | Invoke it when |
|---|---|
| `no-ai-slop` | A draft needs to read like a person wrote it, or you want an audit of which AI patterns it contains |
| `idea-pipeline` | Looking for a product to build: market scan → idea cards → mini-spec, with two approval gates |
| `design-handoff-spec` | A mockup goes to implementation and the developer needs numbers, states and assets |
| `architecture-decision-record` | A decision was made that someone will have to explain in six months |
| `architecture-diagram-doc` | A system diagram exists and nothing describes it |
| `docker-compose-creator` | Standing up a stack of several containers |
| `airflow-dag-builder` | Writing or reviewing an Airflow pipeline |

`no-ai-slop` (with its `eval.md` checklist) and `idea-pipeline` are mine, written
for how I work. The other five started from public skill templates and were
reworked here: translated, given proper frontmatter, and edited. If you recognize
an original, open an issue and I will credit it.
