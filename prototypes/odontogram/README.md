# Isolated odontogram prototype · v0.1

A **fictional, adult-only** clinical charting sandbox for instructor feedback. This is not the production Django application, a real EHR, a diagnostic tool, or a finished educational assessment. No user accounts, patient data entry, database, or remote data storage.

## Deploy on the home lab

Requires Docker Engine, Docker Compose v2, and Git. The project builds locally from a single Python 3.13 slim image. No npm install, pip install, database, secrets, or other services are needed. Initial image pull/build requires internet access.

From a suitable directory on the home lab (for example `/containers` if you own or have write access to it):

```bash
git clone https://github.com/shields10-CAL/cal-dental-app.git
cd cal-dental-app/prototypes/odontogram
docker compose up -d --build
docker compose ps
```

Visit **http://YOUR-HOMELAB-IP:8787** from a trusted LAN browser. Use your normal Docker permission arrangement (e.g. `sudo docker compose` if required). For access on the server only, change the bind to loopback:

```bash
DENTAL_BIND=127.0.0.1 docker compose up -d --build
```

To avoid a port conflict, set an alternate port in a local `.env` file (not committed):

```dotenv
DENTAL_PORT=8788
# DENTAL_BIND=127.0.0.1
```

This prototype listens to the host LAN by default; it has no authentication. Do **not** publish it via the public internet or expose it to untrusted networks. Use fictional data only. It serves only a fixed allowlist of local assets and a health endpoint. Compose runs the app unprivileged, with a read-only filesystem and no elevated capabilities.

### Update or inspect

```bash
# From the prototype directory
git pull --ff-only
docker compose up -d --build
docker compose ps
docker compose logs --tail=50
curl -fsS http://127.0.0.1:8787/healthz
```

If you bind to a specific LAN address, use that address for the health request. If you've overridden the port, substitute it too.

Stop/remove the container (source files and browser storage stay intact):

```bash
docker compose down
```

**Browser storage:** the demo persists in localStorage for the same browser profile and origin. It survives refresh and container rebuild, but not browser data removal, and does not synchronize between devices. The demo has no database or server-side patient data to back up. Undo/redo stacks are session-local; change history is local and capped. This is intentionally temporary, not the eventual student workspace architecture.

## Try the prototype

- The sample uses fictional Morgan Rivera and a mixture of findings/restorations/treatment states. Click **Blank chart** to start with no entries, or **Load sample** to restore the example.
- Select tooth #19; pick occlusal and buccal surfaces in the enlarged schematic or by the labeled surface buttons; select **Caries** and add an entry. Add a planned filling to the same surfaces. Both records remain visible independently.
- Choose a whole-tooth finding or procedure, such as missing tooth, crown, or root canal, and note its marking. Click the record's **Edit** or **Remove** action to correct it. Undo/redo are available within the current page session.
- The all-teeth chart uses Universal numbering: upper #1–16 left-to-right (patient's right to left), lower #32–17 left-to-right. Root shapes are simplified original schematics. Each tooth has a companion surface map; the enlarged diagram is selectable. Small marking labels use status prefix and type abbreviation, e.g. E:FL = existing filling. The chart entry table includes all entries, even when only two badges fit the tooth.
- The status palette and icon marks are **provisional**, not claimed industry-standard. Colors are supplemented by alphabetic prefixes and full text.
- Keyboard: arrow left/right moves through the row, arrow up/down selects the opposite arch's corresponding position, Page Up/Down cycles numerically, M/D/B/F/L/O/I toggle applicable surfaces, Enter while focused on a tooth moves to the editor, Ctrl+Enter or Cmd+Enter adds/saves the current entry, Escape clears the draft. Standard Tab navigates labeled controls. Note fields do not trigger single-letter shortcuts.
- **Periodontal** view tests six-site depth and bleeding input. Enter advances to the next depth field after a valid number; blank remains distinct from zero. Bleeding cycles not recorded → yes → no → not recorded. The site order, fields, and demonstration numeric range are provisional; no diagnosis is calculated.
- **Change history** shows local modifications and corrections. It is not a tamper-resistant audit.
- **Print chart** produces a browser print layout of the same structured chart findings, tooth artwork and recorded periodontal values; select Save as PDF if the browser supports it. This is not the eventual complete patient PDF or server-side report. Print output needs visual inspection on the target browser.

## What to review with Kim

1. Universal numbering and dentist-facing orientation (including anatomical shapes, especially third molars).
2. Usefulness of the illustrated tooth + five-surface companion diagram; anterior/incisal versus posterior/occlusal handling.
3. Whole-tooth versus surface findings, exact catalog wording, colors, glyphs, and simultaneous entries on one surface.
4. Whether rapid keyboard entry and the selected-tooth editor suit real classroom dictation.
5. Required periodontal fields, site order and workflow; whether the print view is useful.

References: [ADA Universal Tooth Designation System](https://www.ada.org/-/media/project/ada-organization/ada/ada-org/files/publications/cdt/universal_tooth_designation_system_valueset_2.pdf), [Open Dental treatment entry](https://opendental.com/manual/entertreatment.html), [Open Dental periodontal chart](https://opendental.com/manual/perio.html). The artwork, UI, and generic condition descriptions are original. No proprietary CDT code catalog or clinical asset is bundled.

## Local development and verification

- Run `python server.py` from this directory (Python 3.12+). The default local port is 8080.
- Model checks (no dependencies): `node --test tests/model.test.mjs`.
- Optional browser checks: install Playwright in a development virtual environment (`pip install playwright` then `python -m playwright install chromium`). In another terminal run `PORT=18787 python server.py`, then `python tests/browser_test.py`. Set `CHROMIUM=/path/to/chromium` to use a locally installed browser. Outputs go to `/tmp/cal-dental-test` by default. These checks are not runtime dependencies.
- Build and run the container with Compose as shown above, inspect health and open the page in Chrome. Test refresh, entry edits, conflicting same-surface marks, keyboard navigation, and print preview.

**Validation performed during initial implementation:** four Node model tests passed; JavaScript and Python syntax checks passed; Compose YAML parsed; all expected static routes and the health endpoint returned HTTP 200; off-allowlist routes returned 404. Generated original SVG artwork was rendered and visually checked. Browser integration/print and Docker runtime checks were not completed because the build environment lacks a working Chromium executable and Docker daemon. Confirm on the home lab and with Kim before classroom use.

## Boundaries and future integration

This is a static ES-module experiment served by a tiny Python standard-library HTTP server, not a substitute for Django/PostgreSQL. The data in `model.mjs` and pure rendering functions in `chart.mjs` are intentionally separable for migration. No dedicated backend, authentication, real patient data, catalog billing codes, records management, multi-user persistence, real audit log, or full PDF implementation. No final clinical validation yet. The repo's Charter, Requirements, Roadmap and Architecture remain the authority for the production product.
