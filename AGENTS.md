# Resume workflow

- Edit shared resume content in `src/data/resume.json`. Both Astro and the PDF generator read it.
- Run `pnpm build` and `python3 scripts/check_build.py` before committing data, template, or print changes. Do not commit generated PDFs.
- GitHub Actions deploys the tested `dist` artifact from main after Pages source is set to GitHub Actions. The old manual `gh-pages` and browser-print skills are superseded.
- A local build or pull request is not a publication. Verify both live URLs after deployment.
