# CAL Dental Charting — Architecture Decision Record

**Status:** Recommended baseline, to validate in prototype | December 29, 2026  
**Decision:** Modular server-rendered Django monolith, PostgreSQL and original interactive SVG.

## Technology choices

| Area | Choice | Rationale |
|---|---|---|
| Backend | Python 3.13, Django 5.2 LTS | Mature ORM, migrations, forms, session auth, security protections, tests; one cohesive framework |
| Database | PostgreSQL (supported pinned major and patch; select verified image during bootstrap) | Reliable concurrent transactions and relational integrity without 30 separate databases |
| Frontend | Django templates, semantic HTML, CSS, vanilla JavaScript ES modules | Easy to understand; responsive browser UI; focused interactive charting without SPA build complexity |
| Chart | Original scalable SVG, structured clinical data | Accurate hit targets, keyboard interaction, reusable vector render for report. Do not model state as painted pixels |
| Uploads | Pillow image validation/normalization, private disk volume | Simple image support with explicit permissions and limits |
| PDF | WeasyPrint, dedicated server-rendered report template | Predictable paginated PDF from structured data; SVG support. Validate fonts, images and chart fidelity in prototype |
| Production | Gunicorn WSGI, Docker Compose, existing trusted reverse proxy | Two principal containers, minimal operational burden; no dev server in production |
| Testing | Django test client/unit/integration tests; Playwright Chromium E2E | Isolation, persistence, input workflows, regression coverage; 30-user load test |
| Source | GitHub, pinned dependency manifest, tagged releases | Repeatable pull/build/deploy workflow; no secrets or sensitive data in source |

Django 5.2 LTS is supported through April 2028 per the [official Django releases page](https://www.djangoproject.com/download/); choose the latest compatible patched 5.2 version at implementation and pin it. See [Django docs](https://docs.djangoproject.com/en/5.2/), [PostgreSQL documentation](https://www.postgresql.org/docs/), [WeasyPrint supported SVG and PDF capabilities](https://doc.courtbouillon.org/weasyprint/stable/api_reference.html) and [Docker Compose documentation](https://docs.docker.com/compose/).

Alternatives considered: Node/Express plus frontend framework and independent auth stack (more integration machinery for this workflow); standalone SQLite (simpler deployment, but PostgreSQL chosen for concurrent writes); microservices, Kubernetes, Celery/Redis (unnecessary until demonstrated need). Build a few targeted JSON endpoints for chart edits where full form submissions are unsuitable; no separate general-purpose REST API initially.

## Logical modules

- accounts: custom user model defined before first migration, classes and roles, initial credentials and resets; workspace identity independent of email.
- offices: instructor master office, student workspace provisioning, snapshots, master publishing and explicit restore/reset operations.
- patients: demographics, medical history, medications, allergies, dated encounters and patient lookup.
- charting: normalized permanent teeth/surfaces, findings and status changes, periodontal exams and measurements.
- imaging: private assets, metadata, authorized download/view routes and upload validation.
- clinical: vitals, notes, procedure catalog and treatment records.
- reporting: complete patient PDF; baseline comparison from persisted records.
- instructor: friendly customized dashboard; Django built-in admin can be reserved for maintenance rather than everyday teaching.

## Data model (conceptual, not final schema)

Account -> ClassPeriod; Account -> StudentOffice (immutable ID). One MasterOffice. Each office -> Patient (stable ID within owner; optional master_patient_id and baseline_version). Patient -> dated Encounter(s), MedicalHistory, ImageAttachment(s), Finding(s), PeriodontalExam(s), TreatmentPlanItem(s). Findings reference a stable anatomical tooth identifier and one/multiple surface identifiers, type, status, dates and creator; display numbering is derived, not the canonical anatomy. Periodontal exams reference tooth and site. Preserve historical entries and correction events. CatalogEntry includes authorized code and description and active status; store selected values/snapshots on historical procedures. Baseline records are immutable and scoped. Archived workspaces retain previous baseline and change history. AuditEvent captures actor, workspace, subject, action, occurred_at and necessary minimal diffs without credentials.

Master patient copies must receive their own IDs for mutable records. Map stable template-origin identifiers to copied records for deterministic comparisons. Immutable reference image blobs may be deduplicated; individual attachments and editable metadata belong to authorized office. For the first release, favor explicit models and transactions over generic polymorphic/event-sourcing frameworks.

## Isolation and lifecycle

- One app and one database, not separate physical containers per student.
- All reads/writes/exports/media lookup must be constrained by authenticated office and role at the server. Do not trust a workspace ID supplied by the client. Use database foreign keys/constraints and central scoped access helpers; cover every direct-ID route with negative tests.
- Initial provisioning is atomic and idempotent. Additive publish only copies new template identities into selected offices; maintain a provenance registry/tombstones so intentionally removed inherited patients are not silently recreated.
- Restore a patient or reset a workspace only via explicitly confirmed admin action; archive a coherent previous state first. Use transaction locks/version checks to prevent in-flight writes against reset records. Restore/reset creates new baseline for the affected records. Do not silently merge master edits into existing student modifications.
- Version or optimistic-lock chart saves; surface conflict/save error clearly. Prefer small transaction boundaries and structured append/edit requests to full chart overwrites.
- Audit clinically meaningful modifications and admin operations. Define retention with CAL; log no plaintext passwords or whole raw uploads.

## Media and PDF

Private volume for assets, opaque identifiers, authorization before serving; enforce JPEG/PNG decoding, file/dimension/size limits, generated filenames, avoid path traversal and strip identifying metadata when appropriate without misrepresenting image provenance. Original educational image is immutable; display adjustments do not alter it. Do not fetch arbitrary external URLs from the PDF renderer; pass authorized internal asset paths/data only using a restricted fetcher. Original SVG output should derive from the same clinical chart representation as interactive display, using safe fixed templates/geometry and escaped text. PDF is generated on demand and contains full patient record plus deterministic baseline comparisons; no dependence on client printing. Test concurrent generation and limit resources/time; add a worker only if measurements demonstrate need.

## Deployment and security

- Two principal services: app and PostgreSQL. Named or explicitly documented host-mounted data/media volumes. Database internal network only; expose app only to CAL intranet/reverse proxy. Home lab uses fictional test accounts/assets.
- Server secrets provided from environment/secret files external to Git; example file has placeholders. Disable DEBUG, require valid hosts, CSRF and secure session settings, configure trusted proxy only as needed, use HTTPS at school with trusted cert when available. Do not publish the app on the public internet.
- Django password hashers and validation; temporary randomly generated credentials disclosed once to authorized instructor, forced first-login password change, no plaintext retention, rate-limit login attempts, secure credential sheets. Enrollment is teacher-controlled; no public self-registration.
- Run app as non-root with least privilege. No Docker socket or privileged containers. Pin dependency and base-image releases; health endpoints must not expose private data.
- Backup PostgreSQL and the corresponding media volume coherently; verify restore into a separate staged environment. Document reset archive retention and recovery, backup before schema migrations, rollback caveats for non-reversible changes.
- GitHub source contains only code and synthetic test fixtures, not roster, exports, passwords, real records, secret keys, actual classroom volumes, copyrighted screenshots or unlicensed code catalog. Keep app offline-capable aside from initial installation/build.
- Stage on home lab, then deploy from reviewed tags/commits. CAL pulls GitHub and builds via Compose or Portainer; document environment names and restore procedure without hardcoding a hostname or credentials.

## Validation checkpoints

1. Prototype SVG screen/report rendering from the same structured state with representative multi-surface findings.
2. Verify WeasyPrint install and image/SVG fidelity in container; choose a headless-browser renderer only if the prototype demonstrates a blocker.
3. Concurrent student edits and PDF downloads on target-class hardware; choose Gunicorn workers, database pool policy and resource caps based on measurements.
4. Verify actual managed Chromebooks, CAL DNS/HTTPS/port settings and export downloads.
5. Clinical details, code catalog authorization and educational assets are reviewed by Kim before classroom deployment.

No code or live deployment has been performed yet.
