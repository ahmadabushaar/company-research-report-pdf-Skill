# Company Research Report PDF

Public-source company research (owners, register, products, contacts) delivered as a polished Arabic PDF.

![license](https://img.shields.io/badge/license-MIT-green) ![language](https://img.shields.io/badge/language-AR-orange) ![format](https://img.shields.io/badge/format-Agent%20Skill%20(SKILL.md)-blue) ![secrets](https://img.shields.io/badge/secrets-gitleaks%20scanned-brightgreen)

> **Responsible use.** Public sources only, for companies and organizations. Do not use it to profile private individuals.

## What this is

An **Agent Skill**: a `SKILL.md` file with instructions, plus helper files (`references/`, `scripts/`, `assets/`). It follows the open [Agent Skills](https://agentskills.io) format, so it works with any AI agent or LLM, not one vendor. The agent loads it only when your request matches. The skill's instructions are written in Arabic; the agent answers in your language.

## Features

- Researches a company from public sources: website, legal pages, social media, official registers and financial filings.
- Covers identity, products, operations, locations and key public facts.
- Collects everything in one structured dataset, then builds a professional PDF report.
- For companies only: no private individuals.

## Example prompts

Just ask in plain language, in any language. For example:

> Research 'Example GmbH' and make a PDF report

> I have a meeting with this company tomorrow, what should I know?

> Check this supplier before we sign

## What you get

A clean, sourced PDF company report.

## Install

**Any coding agent** (Claude Code, OpenAI Codex, Gemini CLI, Cursor, GitHub Copilot, Windsurf and more), one command:

```bash
npx skills add ahmadabushaar/company-research-report-pdf-Skill
```

**Manually:** clone this repo into your agent's skills folder, for example:

```bash
git clone https://github.com/ahmadabushaar/company-research-report-pdf-Skill.git ~/.claude/skills/company-intelligence   # Claude Code
git clone https://github.com/ahmadabushaar/company-research-report-pdf-Skill.git .agents/skills/company-intelligence     # Codex and other agents (project folder)
```

**Claude.ai / Claude Desktop:** download this repo as ZIP and upload it under *Settings → Capabilities → Skills*.

**Any chat LLM** (ChatGPT, Gemini, Mistral, local models): paste `SKILL.md` into the system prompt or custom instructions, and attach the files from `references/` when the instructions point to them.

## License

MIT.

<div dir="rtl">

## بالعربي

بتبحث عن أي شركة من مصادر عامة، وبتطلعلك تقرير PDF مرتب. للشركات بس، مو للأشخاص.

هاي سكل (Agent Skill) بتشتغل مع أي وكيل ذكاء اصطناعي أو أي LLM، مو بس Claude. ركّبها بأمر واحد: `npx skills add ahmadabushaar/company-research-report-pdf-Skill`، أو انسخ محتوى `SKILL.md` كتعليمات للموديل اللي بتستعملو.

</div>

---

Made by [@ahmadabushaar](https://github.com/ahmadabushaar). More skills: see my profile.
