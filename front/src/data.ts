export const REPO = 'asadchaudhary79/agent-audit-skills';
export const GITHUB = `https://github.com/${REPO}`;
export const RAW = `https://raw.githubusercontent.com/${REPO}/main`;
export const VERSION = '1.5.2';

export type Skill = {
  name: string;
  icon: string;
  group: 'Start here' | 'Deep audits' | 'Ship & report' | 'Fix & sell';
  when: string;
  output: string;
  ask: string;
};

export const skills: Skill[] = [
  {
    name: 'project-audit',
    icon: 'layers',
    group: 'Start here',
    when: 'You take over a project or prepare for launch and want everything reviewed.',
    output: 'Full report folder, scorecard, action plan, client report',
    ask: 'Run a full project audit.',
  },
  {
    name: 'quick-project-scan',
    icon: 'zap',
    group: 'Start here',
    when: 'You just got a repo and need a 20-minute orientation and triage.',
    output: 'Project overview, onboarding guide, red flags',
    ask: 'I just got this repo. Give me an overview.',
  },
  {
    name: 'security-audit',
    icon: 'shield',
    group: 'Deep audits',
    when: 'Secrets, auth, authorization, injection, RLS, headers, webhooks and AI features.',
    output: 'Security audit with a route × guard matrix',
    ask: 'Security audit, offline only, don’t touch production.',
  },
  {
    name: 'database-audit',
    icon: 'db',
    group: 'Deep audits',
    when: 'Table-by-table schema review: keys, relations, naming confusion, types, indexes.',
    output: 'ER diagram, confusion list, migration plan',
    ask: 'Audit the database. Where are the tables confusing?',
  },
  {
    name: 'payment-idempotency-audit',
    icon: 'card',
    group: 'Deep audits',
    when: 'The app takes money and you need to know if anyone can be charged twice.',
    output: 'Payment flow matrix ✅ ⚠️ ❌ ❓ per flow',
    ask: 'Can users be charged twice? Check idempotency.',
  },
  {
    name: 'api-security-audit',
    icon: 'plug',
    group: 'Deep audits',
    when: 'OWASP API Top 10 on every REST, GraphQL and RPC operation: BOLA, mass assignment, limits.',
    output: 'Operation inventory and API findings',
    ask: 'Audit our API against the OWASP API Top 10.',
  },
  {
    name: 'multi-tenant-isolation-audit',
    icon: 'tenants',
    group: 'Deep audits',
    when: 'SaaS and B2B: can one customer or workspace ever see another one’s data?',
    output: 'Tenant-scope matrix and staging tests',
    ask: 'Can one customer see another customer’s data?',
  },
  {
    name: 'threat-model',
    icon: 'target',
    group: 'Deep audits',
    when: 'STRIDE threat model with a data-flow diagram and trust boundaries, backed by code.',
    output: 'Data-flow diagram, STRIDE table, top risks',
    ask: 'Build a STRIDE threat model for this app.',
  },
  {
    name: 'architecture-review',
    icon: 'map',
    group: 'Deep audits',
    when: 'Stack and versions, architecture style, boundaries, structure and diagrams.',
    output: 'Tech stack, architecture, Mermaid diagrams',
    ask: 'How is this project built? Draw the architecture.',
  },
  {
    name: 'code-quality-audit',
    icon: 'gauge',
    group: 'Deep audits',
    when: 'Hotspots, duplication, dead code, performance bottlenecks and untested flows.',
    output: 'Quality, performance, tests, tech-debt register',
    ask: 'Where is the tech debt? What should we refactor first?',
  },
  {
    name: 'performance-audit',
    icon: 'speed',
    group: 'Deep audits',
    when: 'N+1 queries, unbounded results, missing indexes, bundle size and rendering waterfalls.',
    output: 'Hot paths and the top 5 wins',
    ask: 'Why will this get slow as we grow?',
  },
  {
    name: 'accessibility-audit',
    icon: 'a11y',
    group: 'Deep audits',
    when: 'WCAG 2.2 AA from the code: labels, keyboard access, focus, contrast and ARIA.',
    output: 'WCAG summary table and fixes',
    ask: 'Run a WCAG 2.2 AA accessibility audit.',
  },
  {
    name: 'dependency-audit',
    icon: 'package',
    group: 'Deep audits',
    when: 'CVEs, outdated and end-of-life packages, supply-chain and licence risk.',
    output: 'Dependency report with an upgrade plan',
    ask: 'Check our dependencies for CVEs and EOL versions.',
  },
  {
    name: 'devops-audit',
    icon: 'server',
    group: 'Deep audits',
    when: 'CI/CD, Docker and IaC, environments, logging, monitoring and backups.',
    output: 'DevOps, CI and observability review',
    ask: 'Review our CI/CD and deployment setup.',
  },
  {
    name: 'agent-config-audit',
    icon: 'bot',
    group: 'Deep audits',
    when: 'Is the repo safe to open with an AI agent? Permissions, hooks, MCP servers, hidden instructions.',
    output: 'Capability matrix and a safety verdict',
    ask: 'Is this repo safe to open with Claude Code?',
  },
  {
    name: 'ai-agent-security-audit',
    icon: 'sparkle',
    group: 'Deep audits',
    when: 'Your app ships a chatbot, copilot or tool-calling agent. Prompt injection, tools, output handling, RAG.',
    output: 'Tool risk matrix and a ship verdict',
    ask: 'Is our AI assistant safe to launch?',
  },
  {
    name: 'compliance-gap-audit',
    icon: 'scale',
    group: 'Deep audits',
    when: 'Healthcare, fintech or EU products that need a HIPAA, PCI, GDPR or SOC 2 gap analysis.',
    output: 'Data map and compliance gap list',
    ask: 'Compliance gap analysis for HIPAA.',
  },
  {
    name: 'client-readiness-report',
    icon: 'flag',
    group: 'Ship & report',
    when: 'You need to tell a client what must happen before production, in plain language.',
    output: 'Go-live status with 🔴 🟠 🟡 🟢 priorities',
    ask: 'Write the client production-readiness report.',
  },
  {
    name: 'change-review',
    icon: 'git',
    group: 'Ship & report',
    when: 'A branch or pull request needs review before merge or deploy.',
    output: 'Change review with a merge verdict',
    ask: 'Review this PR against main before I merge.',
  },
  {
    name: 'remediation-planner',
    icon: 'wrench',
    group: 'Fix & sell',
    when: 'Turn findings into an ordered fix plan, or fix them one branch at a time with a test first.',
    output: 'Remediation plan, fix branches on request',
    ask: 'Plan the fixes from the audit. What do we fix first?',
  },
  {
    name: 'audit-to-proposal',
    icon: 'receipt',
    group: 'Fix & sell',
    when: 'Turn findings into a client proposal with phases, hours and acceptance criteria.',
    output: 'Client-ready scope of work',
    ask: 'Write a proposal from the audit at 60 USD per hour.',
  },
];

export const agents = ['Claude Code', 'OpenAI Codex', 'Cursor', 'Gemini CLI', 'GitHub Copilot', 'OpenCode', 'Goose'];
export const scanners = ['Semgrep', 'gitleaks', 'hadolint', 'zizmor', 'squawk', 'osv-scanner', 'SARIF 2.1.0'];

export type Step = { key: string; title: string; text: string; file: string };
export const steps: Step[] = [
  {
    key: 'Recon',
    title: 'Map the repository once',
    text: 'recon.py detects stacks, entry points, env key names (never values), payment files and churn, then caches recon.json so later skills don’t scan again.',
    file: 'recon.py',
  },
  {
    key: 'Prescan',
    title: 'Let the scanners go first',
    text: '28 local Semgrep rules run offline, plus gitleaks with redaction, hadolint, zizmor and squawk. Hits are candidates, not findings.',
    file: 'prescan.py',
  },
  {
    key: 'Agent review',
    title: 'Spend reasoning where tools are blind',
    text: 'Authorization and ownership, idempotency and races, business logic and the data model. Stack packs load only for the stacks it found.',
    file: 'app/api/webhooks/stripe/route.ts',
  },
  {
    key: 'False-positive gate',
    title: 'Try to prove each finding wrong',
    text: 'Every Medium+ finding lists the controls that would make it false and checks them in the code. Severity follows a rubric with CVSS 4.0 and OWASP Top 10:2025.',
    file: 'findings.json · SEC-007',
  },
  {
    key: 'Verify',
    title: 'Check every file:line',
    text: 'verify_findings.py opens each reported location and confirms the quoted code is really there. Anything that fails is downgraded to needs-verification.',
    file: 'verify_findings.py',
  },
  {
    key: 'Report',
    title: 'Reports people can act on',
    text: 'Markdown reports, findings.csv for Jira or Linear, SARIF for the GitHub Security tab, and a client report with go-live status.',
    file: 'findings_convert.py',
  },
];

export const extras = [
  { icon: 'repeat', title: 'Incremental re-audits', text: 'audit_diff.py reviews only changed files and lists Fixed, Still open, New and Regressed.' },
  { icon: 'split', title: 'Parallel sub-agents', text: 'Large repos split across sub-agents; --merge de-duplicates their findings by fingerprint.' },
  { icon: 'lock', title: 'Secrets stay secret', text: 'Reports name env keys, never values. Evidence that looks like a secret fails verification.' },
  { icon: 'check', title: 'Accepted risks', text: 'Record known trade-offs in .audit-ignore.yml with a reason and an expiry date.' },
  { icon: 'globe', title: 'Report in your language', text: 'English by default. Ask for Roman Urdu, Arabic or Spanish, or a different language for the client.' },
  { icon: 'lock', title: 'Read-only by default', text: 'Nothing is changed until you ask for fixes. Live checks stay read-only, and network scans are opt-in.' },
];

export type InstallTab = { id: string; label: string; note: string; blocks: { title?: string; lang: string; code: string }[] };
export const installTabs: InstallTab[] = [
  {
    id: 'quick',
    label: 'One command',
    note: 'Installs all 21 skills for every agent it finds on your machine. Run it again to update.',
    blocks: [
      { title: 'macOS · Linux · WSL', lang: 'bash', code: `curl -fsSL ${RAW}/install.sh | bash` },
      { title: 'Windows PowerShell', lang: 'powershell', code: `irm ${RAW}/install.ps1 | iex` },
    ],
  },
  {
    id: 'npx',
    label: 'npx skills',
    note: 'Works with 55+ agents and tracks each agent’s current skills folder.',
    blocks: [
      { lang: 'bash', code: `npx skills add ${REPO} --skill '*'` },
      { title: 'Only what you need', lang: 'bash', code: `npx skills add ${REPO} --skill security-audit --skill database-audit` },
    ],
  },
  {
    id: 'claude',
    label: 'Claude plugin',
    note: 'Skills show up namespaced, for example /agent-audit-skills:security-audit.',
    blocks: [
      { lang: 'text', code: `/plugin marketplace add ${REPO}\n/plugin install agent-audit-skills@agent-audit-skills` },
    ],
  },
  {
    id: 'manual',
    label: 'Manual',
    note: 'Each folder under skills/ is self-contained. Copy the ones you want.',
    blocks: [
      { lang: 'bash', code: `git clone ${GITHUB}.git\ncp -r agent-audit-skills/skills/* ~/.claude/skills/` },
    ],
  },
  {
    id: 'chat',
    label: 'No skill support',
    note: 'For ChatGPT or older agents: paste the full audit prompt, or point the agent at one SKILL.md.',
    blocks: [
      { lang: 'text', code: 'Read skills/database-audit/SKILL.md and follow it for this repo.' },
    ],
  },
];

export const agentFolders = [
  ['Claude Code', 'claude', '~/.claude/skills'],
  ['OpenAI Codex', 'codex', '~/.codex/skills'],
  ['Cursor', 'cursor', '~/.cursor/skills'],
  ['Gemini CLI', 'gemini', '~/.gemini/skills'],
  ['GitHub Copilot', 'copilot', '~/.copilot/skills'],
  ['OpenCode', 'opencode', '~/.config/opencode/skills'],
  ['Goose', 'goose', '~/.config/goose/skills'],
];

export const options = [
  ['Report language', 'English', '“report in Roman Urdu”'],
  ['Output folder', 'docs/audit/<date>/', '“save to audits/”'],
  ['Fix mode', 'report-only', '“fix critical issues”'],
  ['Live checks', 'read-only', '“offline only”'],
  ['Compliance', 'auto-detected', '“HIPAA”, “PCI-DSS”, “GDPR”'],
  ['Client details', 'placeholders', '“client is Acme, prepared by DevStitch”'],
];

export const playbooks = [
  { title: 'New or inherited project', flow: ['quick-project-scan', 'project-audit'] },
  { title: 'Before going live', flow: ['project-audit', 'client-readiness-report'] },
  { title: 'Payments and fintech', flow: ['payment-idempotency-audit', 'security-audit', 'database-audit', 'compliance-gap-audit'] },
  { title: 'Healthcare product', flow: ['security-audit', 'database-audit', 'compliance-gap-audit', 'client-readiness-report'] },
  { title: 'Every pull request', flow: ['change-review'] },
  { title: 'Planning a refactor', flow: ['architecture-review', 'code-quality-audit'] },
  { title: 'SaaS before enterprise deals', flow: ['multi-tenant-isolation-audit', 'api-security-audit', 'threat-model'] },
  { title: 'Opening a third-party repo', flow: ['agent-config-audit', 'dependency-audit'] },
  { title: 'Launching an AI feature', flow: ['ai-agent-security-audit', 'threat-model', 'api-security-audit'] },
  { title: 'From findings to signed work', flow: ['remediation-planner', 'audit-to-proposal'] },
];

export const reportTree = [
  ['00-README.md', 'verdict, scorecard, top findings'],
  ['03-architecture.md', 'Mermaid diagrams'],
  ['06-data-and-database.md', 'ER diagram, confusion list'],
  ['08-security-audit.md', 'route × guard matrix'],
  ['08b-payments-and-idempotency.md', 'flow matrix ✅ ⚠️ ❌ ❓'],
  ['09-secrets-and-env.md', 'names only, never values'],
  ['16-action-plan.md', 'now · this week · backlog'],
  ['18-client-production-readiness-report.md', '🛑 ⚠️ ✅ go-live status'],
  ['19-threat-model.md', 'STRIDE, data-flow diagram'],
  ['21-tenant-isolation.md', 'tenant-scope matrix'],
  ['24-remediation-plan.md', 'fix order, test first'],
  ['25-proposal.md', 'phases, hours, sign-off'],
  ['findings.json', 'canonical, schema-validated'],
  ['findings.csv', 'Jira · Linear · Sheets'],
  ['findings.sarif', 'GitHub Security tab, with the fix'],
  ['findings.html', 'developer report: current vs fixed code'],
];

export const faq = [
  {
    q: 'Which agents does this work with?',
    a: 'Any agent that reads Agent Skills: Claude Code, OpenAI Codex, Cursor, Gemini CLI, GitHub Copilot, OpenCode and Goose. The npx skills installer covers 55+ agents. Agents without skill support can use the plain audit prompt.',
  },
  {
    q: 'Will it change my code?',
    a: 'No. Every skill is report-only by default. It edits code only when you ask for fixes, and it still asks before migrations, upgrades or key rotation.',
  },
  {
    q: 'Does my code leave my machine?',
    a: 'The helper scripts run locally and offline. Your agent sends code to whichever model provider it already uses. Dependency CVE lookups only run when you pass --allow-network.',
  },
  {
    q: 'Do I need Semgrep or gitleaks installed?',
    a: 'No. The prescan uses whatever scanners you have and skips the rest. Installing them gives the agent a verified head start.',
  },
  {
    q: 'How do you stop invented findings?',
    a: 'A false-positive gate for every Medium+ finding, then verify_findings.py checks each file, line and quoted snippet against the real code. CI runs the whole pipeline on three fixture apps on every change.',
  },
  {
    q: 'Can I contribute?',
    a: 'Yes. It is open source under MIT. Open an issue, add a Semgrep rule, a stack pack or a planted bug, or fix something and open a pull request. The contributing guide lists the checks to run first.',
  },
  {
    q: 'What does it cost?',
    a: 'Nothing. The skills are free and open source under the MIT License. You only pay for the model usage of the agent you already run.',
  },
];
