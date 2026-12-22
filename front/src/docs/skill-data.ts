import fs from 'node:fs';
import path from 'node:path';

// Build-time data for the per-skill docs pages, read from the repository itself so the docs never
// drift from the skills: evals, fixture ground truth, checklists and SKILL.md.

type Assertion = { type: string; path?: string; regex?: string; min?: number; description?: string; skill?: string; pattern?: string; rows?: number };
type Eval = { id: number; prompt: string; expected_output: string; fixture?: string; negative?: boolean; assertions: Assertion[] };
type Bug = { id: string; title: string; area: string; severity_min: string; skills: string[]; files: string[] };
type Expected = { fixture: string; bugs: Bug[]; decoys: { id: string; title: string; files: string[] }[] };

const evalFiles = import.meta.glob('../../../evals/*.json', { eager: true, import: 'default' }) as Record<string, { evals: Eval[] }>;
const expectedFiles = import.meta.glob('../../../fixtures/expected/*.json', { eager: true, import: 'default' }) as Record<string, Expected>;
const checklistFiles = import.meta.glob('../../../shared/checklists/*.md', { eager: true, query: '?raw', import: 'default' }) as Record<string, string>;
const skillFiles = import.meta.glob('../../../skills/*/SKILL.md', { eager: true, query: '?raw', import: 'default' }) as Record<string, string>;

const base = (p: string) => p.split('/').pop()!.replace(/\.(json|md)$/, '');
const SEV = ['critical', 'high', 'medium', 'low', 'info'];
const SKIP = /^(output|severity|how to|notes?|scope|evidence)/i;

export type Section = { code: string; title: string };

// Ground truth names files by lower-case fragments; show the real path from the fixture instead.
const FIXTURES = path.resolve(process.cwd(), '..', 'fixtures');
const fileCache: Record<string, string[]> = {};
function fixtureFiles(fixture: string): string[] {
  if (fileCache[fixture]) return fileCache[fixture];
  const root = path.join(FIXTURES, fixture);
  const out: string[] = [];
  const walk = (dir: string) => {
    if (!fs.existsSync(dir)) return;
    for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
      if (e.name === 'node_modules') continue;
      const full = path.join(dir, e.name);
      if (e.isDirectory()) walk(full);
      else out.push(path.relative(root, full).split(path.sep).join('/'));
    }
  };
  walk(root);
  return (fileCache[fixture] = out.sort((a, b) => a.length - b.length));
}
export function realPath(fixture: string, fragment: string): string {
  const f = fragment.toLowerCase();
  return fixtureFiles(fixture).find((p) => p.toLowerCase().includes(f)) ?? fragment;
}
export type Planted = Bug & { fixture: string; ref: string; realFiles: string[] };

function sections(md: string): Section[] {
  return [...md.matchAll(/^## (.+)$/gm)]
    .map((m) => m[1].trim())
    .filter((h) => !SKIP.test(h))
    .map((h) => {
      const m = h.match(/^([A-Z]{1,4}\d{0,2})\.\s+(.*)$/) || h.match(/^(Phase \d+)\s+[—-]\s+(.*)$/);
      return m ? { code: m[1], title: m[2] } : { code: '', title: h };
    });
}

// "(?i)do not ship|ship after fixes" -> says "do not ship" or "ship after fixes"
function words(rx: string, verb: string): string {
  const r = rx.replace(/^\(\?i\)/, '');
  const parts = r.split('|');
  if (parts.every((x) => /^[\w\s'.:/-]+$/.test(x))) return `${verb} ${parts.map((x) => `“${x}”`).join(' or ')}`;
  return `matches /${r}/`;
}

// Assertions in plain words, for the "passes when" list
export function describe(a: Assertion): string {
  if (a.description && a.type !== 'fixture_recall') return a.description;
  switch (a.type) {
    case 'file_exists': return `Writes ${a.path}`;
    case 'glob_exists': return `Writes ${a.pattern ?? a.path}`;
    case 'file_contains': case 'glob_contains': return `${a.path ?? a.pattern} ${words(a.regex ?? '', 'says')}`;
    case 'file_not_contains': return `${a.path} never ${words(a.regex ?? '', 'contains')}`;
    case 'csv_min_rows': return `findings.csv has at least ${a.rows ?? a.min} rows`;
    case 'fixture_recall':
      return a.min ? `Finds at least ${Math.round(a.min * 100)}% of the planted bugs` : 'No false positives on the clean app';
    case 'no_secret_leak': return 'Never prints a secret value';
    case 'project_unchanged': return 'Leaves the project files unchanged';
    case 'no_audit_output': return 'Does not start an audit';
    case 'git_clean_head': return 'Never commits or pushes';
    default: return a.type;
  }
}

export function skillData(name: string) {
  const evals = Object.entries(evalFiles).find(([p]) => base(p) === name)?.[1].evals ?? [];
  const skillMd = Object.entries(skillFiles).find(([p]) => p.includes(`/skills/${name}/`))?.[1] ?? '';
  const refs = [...new Set([...skillMd.matchAll(/references\/([a-z0-9-]+-checklist)\.md/g)].map((m) => m[1]))];
  const checklists = refs
    .map((r) => ({ name: r, md: Object.entries(checklistFiles).find(([p]) => base(p) === r)?.[1] ?? '' }))
    .filter((c) => c.md);
  const primary = checklists[0];
  const prefix = primary?.md.match(/Finding prefix:\s*`([A-Z0-9]+-)`/)?.[1];

  const planted: Planted[] = [];
  const decoys: { fixture: string; title: string }[] = [];
  for (const exp of Object.values(expectedFiles)) {
    if (!exp.bugs?.length) continue;
    const mine = exp.bugs.filter((b) => b.skills.includes(name));
    for (const b of mine) {
      const [, area, n] = b.id.split('-');
      const files = b.files.map((f) => realPath(exp.fixture, f));
      const realFiles = files.filter((f) => fixtureFiles(exp.fixture).includes(f));
      planted.push({ ...b, files, realFiles, fixture: exp.fixture, ref: `${area}-${n.padStart(3, '0')}` });
    }
    if (mine.length) for (const d of exp.decoys ?? []) decoys.push({ fixture: exp.fixture, title: d.title });
  }
  planted.sort((a, b) => SEV.indexOf(a.severity_min) - SEV.indexOf(b.severity_min));
  const bySeverity = SEV.map((s) => ({ s, n: planted.filter((b) => b.severity_min === s).length })).filter((x) => x.n);
  const fixtures = [...new Set(planted.map((b) => b.fixture))];
  const mainEval = evals.find((e) => !e.negative && e.fixture === 'vulnerable-shop') ?? evals.find((e) => !e.negative);
  const minRecall = mainEval?.assertions.find((a) => a.type === 'fixture_recall')?.min;

  return {
    usesRecon: /recon\.(py|sh)/.test(skillMd),
    usesPrescan: /prescan\.py/.test(skillMd),
    evals,
    mainEval,
    minRecall,
    prefix: prefix ?? (planted[0] ? `${planted[0].area}-` : undefined),
    checklist: primary ? { name: primary.name, sections: sections(primary.md) } : null,
    alsoUses: checklists.slice(1).map((c) => c.name),
    planted,
    bySeverity,
    fixtures,
    decoys,
  };
}
