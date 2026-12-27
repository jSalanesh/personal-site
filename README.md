<div align="center">

# Joseph Sala · Personal Website

**Thoughtful support. Practical tools.**

My home on the web: virtual assistance, operations experience, and a growing portfolio of Python and automation projects.

[Visit the website](https://jpsala.com/) · [Explore my work](https://jpsala.com/portfolio.html) · [Get in touch](https://jpsala.com/contact.html)

</div>

---

## About

This site brings together my background, the services I offer, and the things I'm learning by building. It's a lightweight, five-page portfolio made with **HTML, CSS, and vanilla JavaScript**. There is no framework, build step, or backend.

### Highlights

- **Responsive layouts** for phones, tablets, and desktops.
- **Portrait-led visual identity:** near-black backgrounds, forest-green surfaces, soft white text, and mint-green accents. A green SVG version of the `J>` mark matches the theme; the original orange logo asset is preserved. Bricolage Grotesque headings pair with DM Sans body text.
- **Accessible foundations:** semantic HTML, keyboard skip links, visible focus states, and an expandable mobile menu.
- **Progressive enhancement:** content, navigation, and contact links remain available without JavaScript.
- **Featured Preview Agent case study** connecting Python automation, Google Sheets, publishing, and GoHighLevel workflows, without exposing its private repository or business data.
- **Supporting project showcase** with screenshots, clearly labeled illustrations, and expandable details.
- **Keyboard-accessible workflow tabs** on the homepage and category filters for personal projects. Workflow previews describe real projects; they do not execute code.
- **Simple contact flow** through LinkedIn and OnlineJobs.ph, with a copyable message starter.
- **No analytics or contact-form data collection.**

## Run locally

Open `index.html` directly, or serve the project with Python 3:

```sh
python -m http.server 8000
```

Then visit [localhost:8000](http://localhost:8000). No dependency installation is needed to view the site. Fonts load from Google Fonts, with system-font fallbacks.

## Project structure

| File / directory | Purpose |
| --- | --- |
| `index.html` | Portrait-led introduction, service overview, project walkthroughs, and ways to work together |
| `about.html` | Background, experience, and skills |
| `services.html` | Support areas and how to get started |
| `portfolio.html` | Featured automation case study, personal projects, and learning work |
| `contact.html` | Contact links and message starter |
| `styles.css` | Shared styles and responsive layouts |
| `scripts.js` | Mobile navigation, workflow tabs, project filters, and clipboard helper |
| `personal-pics/`, `pics/`, `proj-pics/` | Profile photos, site assets, and project images |
| `tests/check_site.py` | Static checks and optional browser checks |
| `CNAME` | Custom domain configuration for `jpsala.com` |

## Checks

Run the dependency-free checks for HTML structure, local links, images, metadata, and navigation:

```sh
python tests/check_site.py
```

<details>
<summary>Optional browser checks with Playwright</summary>

Install Playwright and Chromium, then run:

```sh
python -m pip install playwright
python -m playwright install chromium
python tests/check_site.py --browser
```

The browser checks start their own temporary local server and cover all five pages at 320, 390, 768, 1024, and 1440 pixels. They also check the mobile menu, workflow tabs and their keyboard controls, project filters and counts, expandable project details, featured case-study navigation and contact link, keyboard skip link, clipboard action, and JavaScript-free fallback.

</details>

## Deployment & maintenance

The site is compatible with GitHub Pages and uses `CNAME` for the custom domain. There is no build step or deployment automation included in this repository.

Navigation and footer markup are shared by convention, not templates. Update all five HTML pages when changing those links.

## License

[MIT](LICENSE) · Joseph Sala
