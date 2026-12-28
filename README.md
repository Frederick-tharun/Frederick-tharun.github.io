# Frederick Tharun Theodore — portfolio

**Live site:** https://frederick-tharun.github.io

Personal portfolio: career, skills, achievements, publications and projects of a data scientist
with hands-on AI and machine learning experience, based in Erlangen, Germany.

## How it works

Plain HTML, CSS and JavaScript with no build step, hosted on GitHub Pages. Every piece of content
lives in one file, [`data/portfolio.json`](data/portfolio.json), and the site renders all pages from it.
The same file is the source for tailored CVs, so the website and the CV never drift apart.

```
index.html                     page shell and navigation
data/portfolio.json            all content: profile, experience, education, projects,
                               achievements, publications, skills, languages
assets/js/main.js              renders every page from portfolio.json (hash routes)
assets/css/style.css           design; light by default, dark via the moon button
assets/cv/                     the downloadable CV (Frederick_Theodore_CV.pdf)
assets/img/                    favicon and project images (assets/img/projects/<id>/)
assets/fonts/                  Inter, self-hosted (SIL Open Font License), so no visitor
                               data is sent to Google
```

Pages: `#home`, `#career`, `#skills`, `#achievements`, `#publications`, `#projects`, `#contact`,
and `#project-<id>` for each project.

## Updating

Edit `data/portfolio.json` and commit; GitHub Pages republishes within a minute or two.
When `style.css` or `main.js` change, bump the `?v=` number on their links in `index.html` so browsers
don't keep serving the old copies (GitHub Pages lets browsers cache files for up to 10 minutes).
Keep the JSON valid: a missing comma or quote stops the pages from loading.

### Adding a project

Add an entry to `projects`. It appears on the Projects page, in the home page's Latest updates
(sorted by `date`), and gets its own shareable page at `https://frederick-tharun.github.io/#project-<id>`.

```json
{
  "id": "short-id",
  "title": "Project name: what it does",
  "period": "Dec 2026",
  "date": "2026-12",
  "categories": ["Machine learning"],
  "featured": false,
  "status": "Completed",
  "award": "",
  "summary": "One or two sentences on what it is.",
  "coverTitle": "One line shown large on the project cover",
  "metrics": [{ "value": "92%", "label": "What the number measures" }],
  "tags": ["Python", "scikit-learn"],
  "github": "https://github.com/Frederick-tharun/repo-name",
  "image": "",
  "problem": "Why it matters.",
  "approach": ["What I built, step by step."],
  "results": ["What came out of it, with numbers."],
  "gallery": [{ "src": "assets/img/projects/short-id/figure.webp", "fig": "Figure 1", "caption": "What it shows." }]
}
```

`featured: true` puts a project at the top. Categories become filter tabs automatically.
`image` replaces the generated cover with a picture; `gallery` adds a figure section to the project page.

### Other updates

- **CV:** replace `assets/cv/Frederick_Theodore_CV.pdf` (keep the file name).
- **Photo:** add it under `assets/img/` and set `profile.photo` to its path.
- **Achievements, publications, skills, experience:** edit the matching list in `portfolio.json`.

## Preview locally

```bash
python3 -m http.server 8000
# open http://localhost:8000
```

Opening `index.html` straight from the file system won't load the JSON; use the local server.


## Automated checks

GitHub Actions runs content integrity and Chromium smoke tests on pushes and pull requests. The checks verify project data, local images and CV, route navigation, project detail pages, figure zoom, theme persistence, mobile navigation and malformed URL recovery. They run against a local copy and do not deploy the site or contact external services.

```bash
python tests/test_integrity.py -v
python -m pip install playwright==1.51.0
python -m playwright install chromium
python tests/test_browser.py -v
```
