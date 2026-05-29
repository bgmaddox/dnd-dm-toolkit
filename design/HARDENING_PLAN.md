# Hardening Plan — Auth & Offline Build

Two follow-ups deferred from the v1.4.2 security pass (input validation + SSRF fixes).
Both are larger than a single edit and change how the app is deployed/served, so they
get their own plan rather than being bundled into a bugfix.

---

## 1. Authentication on the network-exposed service

### Problem
`dnd-toolkit.service` binds uvicorn to `0.0.0.0:8502`, so the API is reachable by any
device on the LAN and over Tailscale. There is no auth layer in the app itself. The
v1.4.2 pass closed path-traversal and SSRF, but every endpoint is still callable by
anyone who can reach the port. For a single-DM home tool that is mostly acceptable,
but "anyone on my network can read/write my campaign files and burn my Claude credits"
is not a great default.

### Two approaches

**Pragmatist — Caddy basic-auth in front of the service (recommended)**
- Caddy already runs on the Pi as the reverse proxy (port 80). Add a `basicauth` block
  to the DnD route and keep uvicorn bound to `127.0.0.1` (or a Tailscale-only address)
  so the port isn't directly exposed.
- Why it works: zero app code changes, credentials live in Caddy config, and it covers
  every current and future endpoint automatically. Browser remembers the login.
- What it enables: a single shared password gate good enough for a home tool, plus TLS
  if routed through Caddy's HTTPS.

**Skeptic — app-level auth (API key / session middleware)**
- What could go wrong: more code to maintain, a login UI to build, token storage in the
  SPA, and a new surface to get wrong. The portable/desktop build (PORTABLE mode, runs on
  `localhost`) does NOT want a password prompt — so auth would have to be conditional on
  deployment mode, adding branching.
- Hidden cost: every new endpoint must remember to apply the dependency; easy to miss
  (exactly the inconsistency that caused the traversal bugs).
- Simpler alternative: the Caddy approach above sidesteps all of this.

### Recommendation
Caddy basic-auth + bind uvicorn to loopback/Tailscale only. App-level auth is overkill
for the threat model (home network, single user) and conflicts with portable mode.

### Implementation steps
1. **Bind the service privately.** Change `dnd-toolkit.service` ExecStart from
   `--host 0.0.0.0` to `--host 127.0.0.1` (Caddy proxies to it locally) — or to the
   Tailscale IP `100.80.40.124` if access over Tailscale without Caddy is required.
2. **Add a Caddy route** (see `/CODING/Pi` for the existing Caddyfile) for the DnD app:
   ```
   rachett.local:8502 {        # or a path under the main host
       basicauth {
           dm <bcrypt-hash>
       }
       reverse_proxy 127.0.0.1:8502
   }
   ```
   Generate the hash with `caddy hash-password`.
3. **Reload Caddy** and confirm the port no longer answers unauthenticated requests.
4. **Leave PORTABLE mode untouched** — it runs on `localhost` with no proxy, so no auth
   prompt for desktop users. Document this split in `USER_GUIDE.md`.
5. **Store the credential** alongside other Pi secrets (not in git).

### Risks / notes
- Basic-auth over plain HTTP on the LAN sends the password base64-encoded; fine inside a
  trusted home network + Tailscale, but enable Caddy HTTPS if exposing more broadly.
- `/api/updates/check` and static assets will also sit behind auth — acceptable.
- Effort: ~30 min, config-only, no app redeploy needed beyond the service file change.

---

## 2. Remove the in-browser Babel / CDN dependency (fix offline "portable" mode)

### Problem
`tools/dm_toolkit.html` loads React, ReactDOM, and `@babel/standalone` from unpkg, then
ships ~4000 lines inside a single `<script type="text/babel">` block that Babel transpiles
**in the browser on every page load**. Two consequences:
- **Performance:** full re-transpile of the SPA on each load — measurable startup lag.
- **Correctness vs. the marketing:** `USER_GUIDE.md` claims portable mode "works on any
  computer that has Python installed" and can run "from a USB drive." With no internet,
  the unpkg scripts 404 and the app is a blank page. The offline promise is currently false.

### Two approaches

**Pragmatist — vendor the UMD bundles locally, keep runtime Babel out (recommended first step)**
- Download pinned React/ReactDOM production UMD builds into `tools/vendor/` and reference
  them locally. Pre-transpile the JSX once with a tiny build step (esbuild) into a plain
  `tools/dm_toolkit.js`, and have the HTML load that instead of the Babel block.
- Why it works: removes both the CDN dependency AND the per-load transpile cost. Output is
  a static `.js` file the existing `StaticFiles` mount already serves.
- What it enables: genuinely offline + faster cold start, with minimal change to the
  authoring model (still one source file, just compiled).

**Skeptic — full Vite/bundler migration with modules**
- What could go wrong: large refactor of a working 4000-line single-file SPA into modules,
  new toolchain, new failure modes in the package/dist script, and the `scripts/package.py`
  flow has to learn to run a build. High effort for a tool that currently "just works."
- Hidden cost: the in-HTML `/*EDITMODE-BEGIN*/` tweak markers and the single-file simplicity
  are deliberate; a module split fights that.
- Simpler alternative: the vendor + single-file esbuild step above gets ~90% of the benefit
  for ~10% of the work.

### Recommendation
Do the pragmatist path: pin + vendor React UMD locally, add a one-shot esbuild transpile of
the JSX to a static file, drop `@babel/standalone`. Defer any full bundler migration unless
the SPA is later split into modules.

### Implementation steps
1. **Vendor React.** Save `react.production.min.js` + `react-dom.production.min.js`
   (pinned to 18.3.1, matching current) into `tools/vendor/`. Update the `<script src>`
   tags to local paths.
2. **Extract the JSX.** Move the `<script type="text/babel">` body into
   `tools/dm_toolkit.src.jsx` (kept as the editable source).
3. **Add a build step.** `scripts/build_ui.py` (or a npm script) runs esbuild:
   `esbuild dm_toolkit.src.jsx --bundle --format=iife --outfile=tools/dm_toolkit.js`
   (esbuild ships a standalone binary — no node_modules needed at runtime).
4. **Update the HTML** to load `tools/dm_toolkit.js` and remove the Babel CDN script.
5. **Wire into packaging.** Call the UI build at the top of `scripts/package.py` so dist
   always ships the compiled JS. Also run it before Pi deploy.
6. **Preserve EDITMODE markers** — keep them in the `.src.jsx`; they survive transpile as
   long as esbuild doesn't strip the comments (use `--legal-comments=inline` or keep them
   in code, not comments, if needed).
7. **Re-test every tab** in a browser (golden path + offline with network throttled to
   "offline") before shipping.

### Risks / notes
- The `text/babel` block uses no JS modules / imports today, so esbuild bundling is trivial.
- Keep the React version pin identical to avoid behavior changes.
- Verify the integrity-hashed CDN tags are fully removed (no mixed local/CDN loading).
- Effort: ~2–3 hrs including per-tab regression check. Bigger than #1; sequence it second.

---

## Suggested sequencing
1. **#1 (auth)** first — config-only, ~30 min, immediately reduces exposure.
2. **#2 (offline build)** second — code + tooling change, needs a full UI regression pass.
