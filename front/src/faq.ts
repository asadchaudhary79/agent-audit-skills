// Questions for /faq/. Answers are small HTML strings (links and <code> only); the FAQPage
// JSON-LD strips the tags. Keep every answer true to the repository: no claims we can't back.
import { REPO, GITHUB, skills } from './data';

export type QA = { id: string; q: string; a: string };
export type FaqGroup = { id: string; title: string; icon: string; items: QA[] };

const n = skills.length;

export const faqGroups: FaqGroup[] = [
  {
    id: 'basics',
    title: 'Getting started',
    icon: 'zap',
    items: [
      {
        id: 'what-is-it',
        q: 'What is Agent Audit Skills?',
        a: `A set of ${n} open-source skills in the Agent Skills format. Each skill is a <code>SKILL.md</code> with checklists, report templates and small helper scripts. Your AI coding agent follows it to audit a codebase and writes a report to <code>docs/audit/&lt;date&gt;/</code> in your project.`,
      },
      {
        id: 'which-agents',
        q: 'Which agents does it work with?',
        a: 'Any agent that reads Agent Skills: Claude Code, OpenAI Codex, Cursor, Gemini CLI, GitHub Copilot, OpenCode and Goose. The <code>npx skills</code> installer covers 55+ agents. Agents without skill support can use the plain audit prompt.',
      },
      {
        id: 'install',
        q: 'How do I install it?',
        a: `Run <code>npx skills add ${REPO} --skill '*'</code> to install every skill, or name only the ones you want. In Claude Code you can also add it as a plugin. See <a href="/docs/installation/">Installation</a> for every method and where the files go.`,
      },
      {
        id: 'which-skill',
        q: 'Which skill should I start with?',
        a: 'New to a repo? <a href="/docs/skills/quick-project-scan/">quick-project-scan</a> gives you an overview and red flags in about 20 minutes. Want everything reviewed before launch? <a href="/docs/skills/project-audit/">project-audit</a> runs the full set. If you already know the worry (payments, database, API, accessibility), go straight to that skill.',
      },
      {
        id: 'how-to-run',
        q: 'How do I start an audit?',
        a: 'Open your agent in the project and ask in plain language, for example “run a security audit” or “check if anyone can be charged twice”. The agent picks the skill from its description. Add options in the same sentence, such as “offline only” or “report in Spanish”. See <a href="/docs/usage/">Asking and options</a>.',
      },
      {
        id: 'python',
        q: 'Do I need Python?',
        a: 'It helps. The helper scripts (recon, prescan, verification, converters) need Python 3 and use only the standard library, so there is nothing to pip install. Without Python the agent still audits and writes the report, but it skips those steps and says so.',
      },
      {
        id: 'scanners',
        q: 'Do I need Semgrep or gitleaks installed?',
        a: 'No. The prescan uses whatever scanners you have (Semgrep, gitleaks, hadolint, zizmor, squawk) and skips the rest. Installing them gives the agent a verified head start. See <a href="/docs/prescan/">Prescan and scanners</a>.',
      },
    ],
  },
  {
    id: 'safety',
    title: 'Safety and privacy',
    icon: 'lock',
    items: [
      {
        id: 'change-code',
        q: 'Will it change my code?',
        a: 'No. Every skill is report-only by default and writes only inside the report folder. It edits code only when you ask for fixes, and it still asks before migrations, dependency upgrades or key rotation.',
      },
      {
        id: 'code-leaves',
        q: 'Does my code leave my machine?',
        a: 'The helper scripts run locally and offline. Your agent sends code to whichever model provider it already uses, as it does for any other task. Dependency CVE lookups only run when you allow network access (<code>--allow-network</code>).',
      },
      {
        id: 'production',
        q: 'Is it safe to run against production?',
        a: 'The skills assume any connection might be production. Live checks are read-only (for example SELECT queries and GET requests), and you can turn them off completely by saying “offline only”. Nothing is written to your database or services. See the <a href="/docs/safety/">Safety model</a>.',
      },
      {
        id: 'secrets',
        q: 'Will secrets end up in the report?',
        a: 'They should not. Reports list secret <em>names</em>, never values. gitleaks results are stored redacted, <code>verify_findings.py</code> flags any evidence that looks like a key or token, and the GitHub issues export replaces secret-looking text with <code>[redacted]</code>. If a secret is exposed, the finding tells you to rotate it.',
      },
      {
        id: 'github-writes',
        q: 'Does it post anything to GitHub on its own?',
        a: 'No. It only talks to GitHub when you set that up: the GitHub Action uploads SARIF and writes a run summary, and <code>issues_export.py --create</code> opens issues only after you confirm. The agent never pushes, opens pull requests or merges.',
      },
    ],
  },
  {
    id: 'accuracy',
    title: 'Findings and accuracy',
    icon: 'target',
    items: [
      {
        id: 'invented-findings',
        q: 'How do you stop invented findings?',
        a: 'Two checks. A false-positive gate makes the agent list what would make each Medium+ finding false and check it in the code. Then <code>verify_findings.py</code> opens every reported file and line and confirms the quoted code is really there; anything that does not match becomes <code>needs-verification</code>. See <a href="/docs/verification/">Verification and false positives</a>.',
      },
      {
        id: 'how-accurate',
        q: 'How accurate is it?',
        a: 'It is measured, not guessed. Test apps with planted bugs and decoys run in CI on every change, and the scanners alone already find 18 of 61 bugs in <code>vulnerable-shop</code>, 12 of 21 in <code>express-mongo-api</code> and 26 of 31 in <code>python-api</code>, with no false positives on the clean twin. An agent run has to beat that baseline. Per-skill agent benchmarks are not published yet. See <a href="/docs/quality/">Quality, fixtures and evals</a>.',
      },
      {
        id: 'severity',
        q: 'What do the severity levels mean?',
        a: 'Critical, High, Medium, Low and Info follow a written rubric mapped to CVSS 4.0 and the OWASP Top 10:2025. Each finding also gets a client priority (P0 to P3) and an effort estimate. See <a href="/docs/findings/">Findings and severity</a>.',
      },
      {
        id: 'needs-verification',
        q: 'What does “needs-verification” mean?',
        a: 'The quoted code could not be matched at the reported file and line, or the agent could not confirm the issue. Treat it as a lead: check it yourself before you act on it or pass it on.',
      },
      {
        id: 'disagree',
        q: 'I disagree with a finding. How do I hide it?',
        a: 'Record it as an accepted risk in <code>.audit-ignore.yml</code> with a reason, an owner and an expiry date. It stays visible in the report, is left out of SARIF and the CI gate, and comes back as open when it expires. See <a href="/docs/accepted-risks/">Accepted risks</a>.',
      },
      {
        id: 'pentest',
        q: 'Does this replace a penetration test or a compliance audit?',
        a: 'No. It is a careful code review that your agent runs, backed by scanners and verified against the code. It does not attack your live systems, and <code>compliance-gap-audit</code> gives a gap analysis, not a certification. Use it to find and fix problems early, and before paying for a pentest.',
      },
    ],
  },
  {
    id: 'reports',
    title: 'Reports and fixing',
    icon: 'file',
    items: [
      {
        id: 'where-report',
        q: 'Where does the report go and what is in it?',
        a: 'In <code>docs/audit/&lt;date&gt;/</code>: a <code>00-README.md</code> with the verdict and top findings, one numbered file per area, and <code>findings.json</code> with CSV, SARIF and an offline <code>findings.html</code> that shows the current and fixed code side by side. See <a href="/docs/reports/">Reading the reports</a> or open the <a href="/sample-report/">sample report</a>.',
      },
      {
        id: 'client-report',
        q: 'Can I send the report to a client?',
        a: 'Yes, that is what <a href="/docs/skills/client-readiness-report/">client-readiness-report</a> is for: a plain-language report with a go-live status and P0 to P3 items, without file paths or exploit steps. Read it before you send it.',
      },
      {
        id: 'language',
        q: 'Can the report be in another language?',
        a: 'Yes. Say “report in Roman Urdu”, “in Arabic” or any other language. Code, file paths and identifiers stay in English. The client report can have its own language.',
      },
      {
        id: 'tickets',
        q: 'Can findings become GitHub issues or Jira tickets?',
        a: 'Yes. <code>issues_export.py</code> turns each open finding into a GitHub issue with labels, a link to the exact line and the fix, and skips findings that already have an issue. <code>findings.csv</code> imports into Jira, Linear or a spreadsheet. See <a href="/docs/reports/#turn-findings-into-github-issues">GitHub issues</a>.',
      },
      {
        id: 'fix',
        q: 'Can it fix the problems it finds?',
        a: 'When you ask. <a href="/docs/skills/remediation-planner/">remediation-planner</a> orders the fixes, and in fix mode works one finding per branch: a test that fails first, the smallest fix, the full test suite. It never pushes or merges; you review each branch.',
      },
      {
        id: 're-audit',
        q: 'How do I check that the fixes worked?',
        a: 'Run the audit again. Incremental mode reviews only what changed, and <code>audit_diff.py</code> writes <code>audit-diff.md</code> with Fixed, Still open, New and Regressed. See <a href="/docs/re-audits/">Re-audits</a>.',
      },
    ],
  },
  {
    id: 'ci',
    title: 'CI and teams',
    icon: 'git',
    items: [
      {
        id: 'every-pr',
        q: 'Can it review every pull request?',
        a: 'Yes, with the GitHub Action. It runs a skill on the change, uploads SARIF to the Security tab and fails the job only on <em>new</em> findings at or above the level you choose. See <a href="/docs/ci/">CI and GitHub code scanning</a>.',
      },
      {
        id: 'action-key',
        q: 'What does the GitHub Action need?',
        a: 'An <code>ANTHROPIC_API_KEY</code> secret (or a Claude Code OAuth token), because the Action runs Claude Code. Pin it to a release tag or commit SHA.',
      },
      {
        id: 'old-findings',
        q: 'We have many old findings. Will CI fail on all of them?',
        a: 'No. Save today’s findings as a baseline with <code>audit_gate.py --write-baseline</code>. After that the gate fails only on findings that are new, and accepted risks never block.',
      },
      {
        id: 'big-repo',
        q: 'Does it work on large repositories and monorepos?',
        a: 'Yes, in steps. Ask for one skill or one phase per session, use parallel sub-agents if your agent supports them, and re-audit only what changed. A long audit keeps <code>AUDIT_PROGRESS.md</code>, so you can resume where it stopped.',
      },
    ],
  },
  {
    id: 'stacks',
    title: 'Stacks and languages',
    icon: 'layers',
    items: [
      {
        id: 'languages',
        q: 'Which languages and frameworks does it support?',
        a: 'The checklists work on any code the agent can read. Extra depth comes from stack packs for Next.js, Supabase, Stripe, Prisma, Django, FastAPI and Flask, Expo and React Native, Express and NestJS, and MongoDB. The local Semgrep rules cover JavaScript, TypeScript and Python.',
      },
      {
        id: 'detect-stack',
        q: 'How does it know which stack I use?',
        a: '<code>recon.py</code> reads your manifests and files once (for example <code>package.json</code>, <code>requirements.txt</code>, <code>manage.py</code>), writes <code>recon.json</code>, and the skill loads only the matching packs. See <a href="/docs/stack-packs/">Stack packs</a>.',
      },
      {
        id: 'ai-features',
        q: 'Can it audit an app with AI features or agents?',
        a: 'Yes. <a href="/docs/skills/ai-agent-security-audit/">ai-agent-security-audit</a> checks chatbots, copilots and tool-calling agents against the OWASP LLM and Agentic Top 10, and <a href="/docs/skills/agent-config-audit/">agent-config-audit</a> checks a repo’s own agent settings, hooks and MCP servers before you open it with an agent.',
      },
    ],
  },
  {
    id: 'project',
    title: 'Cost and project',
    icon: 'package',
    items: [
      {
        id: 'cost',
        q: 'What does it cost?',
        a: 'Nothing. The skills are free and open source under the MIT License. You only pay for the model usage of the agent you already run.',
      },
      {
        id: 'commercial',
        q: 'Can I use it for client work?',
        a: 'Yes. The MIT License allows commercial use. <a href="/docs/skills/audit-to-proposal/">audit-to-proposal</a> even turns an audit into a scope of work with phases, hours and acceptance criteria.',
      },
      {
        id: 'contribute',
        q: 'Can I contribute?',
        a: `Yes. Open an issue, add a Semgrep rule, a stack pack or a planted bug, or fix something and open a pull request. The <a href="/docs/contributing/">contributing guide</a> lists the checks to run first.`,
      },
      {
        id: 'security-report',
        q: 'I found a security problem in the skills. Where do I report it?',
        a: `Please follow the <a href="${GITHUB}/blob/main/SECURITY.md" target="_blank" rel="noopener">security policy</a> instead of opening a public issue.`,
      },
      {
        id: 'updates',
        q: 'How do I update to the latest version?',
        a: `Run the install command again. Every change is listed in the <a href="${GITHUB}/blob/main/CHANGELOG.md" target="_blank" rel="noopener">changelog</a> and on the <a href="${GITHUB}/releases" target="_blank" rel="noopener">releases page</a>.`,
      },
    ],
  },
];

export const faqCount = faqGroups.reduce((t, g) => t + g.items.length, 0);
export const stripTags = (h: string) =>
  h.replace(/<[^>]+>/g, '').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
