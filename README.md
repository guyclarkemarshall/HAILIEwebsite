# HAILIE — Housing AI Leadership & Implementation Exchange

This repository contains the static website codebase for HAILIE ([hailienetwork.org](https://hailienetwork.org)). 

HAILIE is an independent, vendor-neutral community for social housing leaders using Artificial Intelligence responsibly. It brings CEOs, boards, IT and digital teams, and senior service leaders together to share practical guidance, peer learning, and events.

---

## 🛠️ Tech Stack & Structure

- **Core**: Semantic HTML5 and Vanilla Javascript.
- **Styling**: Vanilla CSS (`css/style.css`).
- **Web Server**: Caddy (configured for Railway deployment).
- **Integrations**: Sentry Browser SDK (dynamic loader).

### Directory Map
```
├── js/
│   └── main.js             # General interactive logic & Sentry loader
├── css/
│   └── style.css           # Core styling system (tokens, components, utilities)
├── Images/                 # Logo and visual page assets
├── resources/              # HTML guides, checklists, and templates
├── demos/                  # Data demos, built from demos/data/*.csv by tools/build_demo_pages.py
├── tools/                  # Build script for the data demos
├── submissions/            # Service that receives document submissions and saves them to SharePoint
├── Caddyfile               # Caddy server production configuration
├── nixpacks.toml           # Nixpacks environment configuration for Caddy
└── [pages].html            # Main site pages (index, about, events, for-leaders, join, share-a-document, resources, privacy)
```

---

## 🚀 Local Development

To run the site locally, you can use any static file server.

### Option 1: Live Server (VS Code Extension)
Right-click on `index.html` and select **"Open with Live Server"**.

### Option 2: Node.js (via `npx`)
In the root directory, run:
```bash
npx http-server .
```
Open the localhost URL shown in the terminal (usually `http://127.0.0.1:8080`).

---

## 🛰️ Production Deployment (Railway)

This site is optimized for deployment via **Railway** using **Nixpacks** and **Caddy**.

- **Caddy** automatically handles:
  - High-performance static file serving.
  - Automatic `gzip`/`zstd` compression on assets.
  - Security headers (`X-Frame-Options`, `X-Content-Type-Options`, `Referrer-Policy`).
  - Cache-Control headers for CSS, JS, and image assets.
  - Clean/pretty URLs (e.g., serving `/about` to `/about.html` without requiring the extension in the URL).
  
To deploy changes, simply push code to the repository branch connected to Railway. Nixpacks will automatically install Caddy, bind it to the correct port, and spin up the container.

---

## 📄 Document Submission Form

`share-a-document.html` lets members upload a policy, DPIA, board paper or template (PDF or Word, max 10 MB) and choose how HAILIE may use it (publish with attribution, publish anonymised, members only, or internal use only).

The form posts to `/api/submit`. Caddy forwards `/api/*` over Railway's private network to the separate **submissions** service (`submissions/`), which saves each file to the HAILIE SharePoint site (sub-foldered by the permission chosen), logs it in a SharePoint list, emails HAILIE a notification and sends the submitter an acknowledgement from hailie@fuza.co.uk. People submitting do not need an account.

Setup, configuration and the Microsoft 365 permissions it needs are in [`submissions/README.md`](submissions/README.md). If you raise the 10 MB file limit, change `data-max-size-mb` on the form, the help text on the page, and `maxFileBytes` in `submissions/server.js` together.

---

## 📊 Data demos

`demos/housing-datasets.html` and `demos/waiting-list-forecast.html` are generated. Don't edit them by hand:

1. Edit the CSV in `demos/data/`, or the text in `tools/build_demo_pages.py`.
2. Run `python3 tools/build_demo_pages.py` (standard library only). `--check` fails if the pages don't match the data.
3. Rerun it after changing the header or footer in `demos.html`, which both pages reuse.

`demos/waiting-list-forecast/` holds Jack Hogan's dashboard and report from
[his repository](https://github.com/jack-hogan-work/hailie-waiting-list-forecast) at commit `701d6d5`. The only change is a strip
at the top of each. To refresh them, run the script with `--forecast <path to a clone>`. They stay Jack's work; that
repository has no licence file, so check with him before reusing them elsewhere.

---

## ⚙️ Sentry Error Monitoring

Sentry is integrated dynamically using Sentry's Browser CDN SDK (v8.x) with performance tracing and session replay features.

### Configuration
1. Open `js/main.js`.
2. Locate the `SENTRY_DSN` constant near the top:
   ```javascript
   const SENTRY_DSN = 'YOUR_DSN_HERE';
   ```
3. When `SENTRY_DSN` is populated, the Sentry script is dynamically appended to the page header, resolving dynamically for all site pages. If left empty, Sentry is completely disabled with zero runtime overhead.
