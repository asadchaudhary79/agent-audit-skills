import { skills } from '../data';

export type NavItem = { title: string; href: string };
export type NavGroup = { title: string; tab: 'guides' | 'skills' | 'contribute'; items: NavItem[] };

export const tabs = [
  { id: 'guides', title: 'Guides', href: '/docs/' },
  { id: 'skills', title: 'Skills reference', href: '/docs/skills/' },
  { id: 'contribute', title: 'Contribute', href: '/docs/contributing/' },
] as const;

export const nav: NavGroup[] = [
  {
    title: 'Get started',
    tab: 'guides',
    items: [
      { title: 'Overview', href: '/docs/' },
      { title: 'Quickstart', href: '/docs/quickstart/' },
      { title: 'Installation', href: '/docs/installation/' },
      { title: 'Troubleshooting', href: '/docs/troubleshooting/' },
    ],
  },
  {
    title: 'Using the skills',
    tab: 'guides',
    items: [
      { title: 'Asking and options', href: '/docs/usage/' },
      { title: 'Scenario playbooks', href: '/docs/playbooks/' },
      { title: 'Reading the reports', href: '/docs/reports/' },
      { title: 'Findings and severity', href: '/docs/findings/' },
      { title: 'Client readiness report', href: '/docs/client-report/' },
    ],
  },
  {
    title: 'How it works',
    tab: 'guides',
    items: [
      { title: 'The audit pipeline', href: '/docs/pipeline/' },
      { title: 'Prescan and scanners', href: '/docs/prescan/' },
      { title: 'Verification and false positives', href: '/docs/verification/' },
      { title: 'Accepted risks', href: '/docs/accepted-risks/' },
      { title: 'Re-audits and parallel runs', href: '/docs/re-audits/' },
      { title: 'Stack packs', href: '/docs/stack-packs/' },
      { title: 'CI and GitHub code scanning', href: '/docs/ci/' },
    ],
  },
  {
    title: 'Skills reference',
    tab: 'skills',
    items: [
      { title: 'All skills', href: '/docs/skills/' },
      ...skills.map((s) => ({ title: s.name, href: `/docs/skills/${s.name}/` })),
    ],
  },
  {
    title: 'Contribute',
    tab: 'contribute',
    items: [
      { title: 'Contributing guide', href: '/docs/contributing/' },
      { title: 'Quality, fixtures and evals', href: '/docs/quality/' },
      { title: 'Safety model', href: '/docs/safety/' },
    ],
  },
];

export const flat: (NavItem & { group: string; tab: string })[] = nav.flatMap((g) =>
  g.items.map((i) => ({ ...i, group: g.title, tab: g.tab })),
);

export const norm = (p: string) => (p.endsWith('/') ? p : p + '/');
