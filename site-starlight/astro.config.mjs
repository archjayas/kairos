// Kairos documentation site (Astro + Starlight).
// Preview: npm run dev    Build: npm run build    Check links: npm run check-links
// Published under /kairos/starlight/ on the same GitHub Pages site as the MkDocs site.
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';

export default defineConfig({
  site: 'https://archjayas.github.io',
  base: '/kairos/starlight',
  integrations: [
    starlight({
      title: 'Kairos',
      description: 'Build your first AI agent and learn to evaluate it, in plain Python, mainly with Claude.',
      logo: { src: './src/assets/logo.svg', alt: 'Kairos' },
      favicon: '/assets/logo.svg',
      social: [{ icon: 'github', label: 'GitHub', href: 'https://github.com/archjayas/kairos' }],
      editLink: { baseUrl: 'https://github.com/archjayas/kairos/edit/main/site-starlight/src/content/docs/' },
      components: { Banner: './src/components/QuickAccess.astro' },
      customCss: ['./src/styles/kairos.css'],
      sidebar: [
        { label: 'Basics', items: ['overview', 'glossary'] },
        { label: 'Get started', items: ['quickstart', 'how-to/run-the-eval', 'eval-dashboard'] },
        { label: 'Evals', items: ['how-to/add-eval-cases', 'how-to/switch-models'] },
        {
          label: 'Extend',
          items: [
            'how-to/use-mcp',
            'porting',
            'how-to/add-a-tool-field',
            'how-to/use-google-calendar',
            'how-to/package-as-plugin',
            'how-to/build-with-astro',
            'how-to/publish-the-site',
          ],
        },
        { label: 'Progress', items: ['progress', 'how-to/see-your-progress'] },
        {
          label: 'Help',
          items: [
            'troubleshooting',
            'how-to/change-timezone',
            'friction_log_claude',
            'friction_log_claude_docs',
            'friction_log_gemini',
            'friction_log_mcp',
          ],
        },
        { label: 'Release notes', items: ['release-notes'] },
        { label: 'Code on GitHub', link: 'https://github.com/archjayas/kairos' },
      ],
    }),
  ],
});
