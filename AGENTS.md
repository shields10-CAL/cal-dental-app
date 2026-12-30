# CAL Dental Charting — Agent Instructions

You are working on CAL Dental Charting, a simulated dental office for 11th–12th grade CTE students. Begin by reading CHARTER.md, REQUIREMENTS.md, ROADMAP.md and ARCHITECTURE.md. If they conflict, respect the charter for product scope and ask before making material changes.

## Product boundaries

- Build an authentic, original clinical-workflow simulator, not a game, assignment platform, real clinical EHR or diagnostic tool.
- V1 is adult permanent dentition using Universal 1–32, distinct anatomical SVG chart, surface selection, periodontal chart, patient/visit records, JPEG/PNG images, clinical notes/vitals, treatment/code catalog, teacher roster/library/reset tools and full PDF export.
- Use the same interface for formative and summative learning. No assignment entities, hint engine, auto-grading, scheduling, patient-facing summary, real billing, pediatric functionality, FDI toggle or embedded audio in V1 without approved scope changes.
- Do not invent clinical conventions. Flag provisional vocabulary, anatomy, surface orientation, markings, measurements and codes for instructor review. Do not reproduce proprietary screenshots, assets or exact layouts. Use only authorized synthetic or de-identified educational materials and teacher-approved licensed procedure data.
- Keep each student's office logically independent. Master publishing adds only new patients. Explicit restores and resets require confirmation, archive and recoverability; never silently overwrite work.

## Engineering

- Default architecture: Python/Django 5.2 LTS, PostgreSQL, server templates and minimal modular JavaScript, original SVG, WeasyPrint/Pillow, Docker Compose. Prefer readable code over over-engineering; don't add frameworks/services without evidence.
- Use server-side scopes for every office-owned object, including media and exports. Do not rely on client-only role/identity controls. Test cross-user direct ID access, concurrent modification and reset races.
- Validate inputs, use Django auth/CSRF, hash passwords, force temporary password rotation, never log credentials; protect sensitive records even on intranet. Avoid arbitrary URL fetch in report renderer.
- Do not use real patient or real student data in development/test fixtures. No credentials, patient materials, rosters, exports, local database, media or screenshots in Git.
- Keep all application data in durable volumes and design migrations/backup/restore before production changes. Never run destructive database operations against an actual deployment without explicit approval.
- Maintain stable anatomical IDs rather than tying persisted records to display labels; keep chart and PDF output driven by identical structured findings.
- Support pointer, keyboard, navigable focus and Chromebook resolution. Provide accessible labels/statuses; never use color alone.

## Workflow

- First milestone: interactive odontogram prototype; confirm charting with Kim. Distinct prototype, no production data.
- Work in small reviewable changes. Update requirements and decisions as needed; mark deferred features as deferred, not hidden backlog implementation.
- Use GitHub for version control. Document compose build/run, testing, migrations, backup/restore and upgrade steps. Test staged container builds on home lab before proposed CAL deployment.
- For every meaningful change: run relevant automated tests, inspect UI on representative Chromebook viewport, validate the clinical workflow and report omissions or unverified assumptions. For report features, inspect the actual rendered PDF.
- Do not claim successful deployment, correctness, clinical validation, or compatibility without evidence. Record unresolved decisions and limitations for Tobin and Kim.
