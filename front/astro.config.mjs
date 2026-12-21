import { defineConfig } from 'astro/config';

export default defineConfig({
  site: 'https://agent-audit-skills.vercel.app',
  output: 'static',
  markdown: {
    shikiConfig: {
      // Light theme so code is readable on the light code-block background
      theme: 'github-light',
      wrap: false,
    },
  },
});
