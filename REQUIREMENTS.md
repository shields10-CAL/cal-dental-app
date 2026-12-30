# CAL Dental Charting — Requirements

**Baseline:** 0.1 | December 29, 2026  
Read with CHARTER.md. MUST = Version 1 acceptance requirement. SHOULD = Version 1 preference; validate in prototype. Clinical defaults below are provisional until Kim reviews them.

## R01 — Roles, accounts and class periods

- MUST provide one instructor/admin account and individual student accounts with separate roles.
- MUST allow teacher to create a class period, then import a CSV with first name, last name and school email; class is determined by the selected period, not by a required CSV column. Validate rows, duplicate emails and malformed entries before commitment; report invalid rows clearly.
- MUST generate unique temporary passwords, return a secure downloadable credentials sheet once, and force password change on first login. Never persist or log plaintext credentials. Provide per-student password reset with new temporary password and forced change.
- MUST allow the teacher to add/edit student name, email and class membership without changing the internal student identity or losing their work. Normalize and uniquely validate email. Make email the login identifier.
- MUST support logout, session expiration, persistent data and a simple account disable workflow. Students cannot act as instructors or access another student's records.
- SHOULD allow filtering and selection by class, with bulk checkboxes and clear action summaries.

## R02 — Master library and student office lifecycle

- MUST provide a teacher-owned master library, editable using the same patient and charting tools as students, containing zero or multiple fictional patients in a variety of clinical states.
- MUST create each student's office from a master snapshot on initial provisioning, independently copying mutable patient, chart, encounter and note records. Repeated login must not recreate or reset the office.
- MUST preserve a per-patient baseline/version reference and stable identifiers so that exported changes can be compared with the student's starting state. Newly created student patients have no inherited baseline.
- MUST support publish new patients to selected students/classes/all active offices, idempotently adding only new master patient IDs; never silently overwrite records or duplicate patients. A previously deleted inherited patient must not silently reappear as a side effect of publishing.
- MUST provide explicit, confirmed restore of a selected patient to its current master version, and office reset for one or many selected students. Preview affected scope and communicate consequences for student-created patients. No reset or restore may modify the master library.
- MUST archive the prior affected data and its baseline before a destructive restore/reset, make teacher recovery possible, and avoid deleting retained media referenced by archives. Log who/when/what. Subsequent reset uses a fresh snapshot of current master library.
- SHOULD offer a teacher-approved retention/purge process for obsolete archives at semester turnover; retention duration TBD, not automatic deletion by default.
- MUST keep student offices independent while allowing safe shared storage of immutable master reference images with authorized access.

## R03 — Patient management

- MUST list/search by patient name and identifiers, create new patient, edit details and open a persistent chart. Include duplicate warnings rather than forcing merges.
- MUST store fictional name, date of birth, contact/address, emergency contact, prior office, chief complaint, insurance fields, structured medical history, allergies and medications; allow unknown/not supplied where appropriate and distinguish empty from negative. Kim validates exact form.
- MUST support zero or many dated encounters/visits, including historical visits imported from master cases, new encounters and correction history. No calendar/scheduling system.
- MUST distinguish original records and student edits; records belong to the authenticated office, not another office with a same-named patient.
- SHOULD provide non-destructive patient archival rather than permanent delete by default.

## R04 — Odontogram

- MUST use adult Universal numbering 1–32 with clinician-approved orientation and recognizable original anatomical illustrations (appropriate tooth types and roots), visible tooth identifiers, and all 32 teeth represented.
- MUST support clicking/touchpad selection of a tooth and individual surfaces, with clearly named surface selections: mesial, distal, facial/buccal, lingual, occlusal/incisal as appropriate; vocabulary and visual position to be checked with Kim.
- MUST support whole-tooth and one/multiple-surface findings and multiple simultaneous distinct findings per tooth. Preserve historical conditions and procedures; do not flatten a tooth to one status.
- MUST distinguish existing prior treatment, clinical findings, proposed treatment, and completed treatment. Treatment plan also supports recommended/scheduled/completed status without appointment scheduling. Separate observation from intended or performed procedure.
- MUST display visual marks plus textual labels and an accessible legend, including proposed treatment clearly differentiated (Kim's document suggests red). Never rely exclusively on colors. Exact conditions, display symbols and palette are clinical-review items.
- Initial candidate catalog for validation: caries, fractures, fillings, crowns, missing teeth, root canal treatment, implants, bridges, sealants, impacted teeth. Not a definitive clinical catalog.
- MUST allow adding, editing and correcting findings while keeping attributable timestamped history and baseline comparison.
- MUST support full touchpad workflow plus documented keyboard interaction: navigate teeth and surfaces, select, apply, cancel, and efficiently enter sequential findings without trapping focus. Do not bind shortcuts while typing notes.
- SHOULD allow visible selected tooth details and a quick searchable procedure/condition picker; no external clinical diagnosis or auto-interpretation.
- MUST render the same underlying structured findings in screen chart and exported PDF. Original graphics; no copying of proprietary chart artwork or exact layouts.

## R05 — Periodontal charting

- MUST provide a dedicated chart workspace for each dated periodontal exam, record probing depths and bleeding observations for appropriate per-tooth sites, and support keyboard-efficient sequential entry.
- MUST distinguish absent/unrecorded values from measured values. Missing teeth may be skipped and previous exams reviewed.
- SHOULD display measurement history and include exam in patient PDF.
- Kim must approve site order, fields, units, validation rules and symbols; additional periodontal measurements are not implied until approved.

## R06 — Imaging

- MUST upload JPEG and PNG educational radiographs from the Chromebook file picker, subject to configured size/dimension limits and server-side format validation.
- MUST record image type/category, acquisition date (if known), source/prior office, optional tooth/region association and descriptive notes; distinguish acquisition date from import timestamp.
- MUST list and preview images, zoom, rotate and adjust brightness/contrast without altering the original; retain originals and include them in export with metadata. User-adjusted views are non-diagnostic.
- MUST authorize media access and prevent cross-office retrieval even if a URL/ID is known. Do not treat public web image availability alone as proof of authorization or de-identification.
- No sensor capture, DICOM parsing, image interpretation or diagnostic features in V1.

## R07 — Clinical notes and treatment plan

- MUST store structured vitals and dated clinical notes for an encounter, with provisional SOAP (subjective/objective/assessment/plan) fields and a separate freeform note area. Kim confirms exact fields and terminology.
- MUST provide treatment procedure selection, optional tooth/surface links, status and date; allow recommended/planned, scheduled and completed procedures to be distinguished. Record billable identifier where relevant.
- MUST provide a configurable procedure catalog, teacher-editable/importable and searchable by code/description, with active/inactive distinction; retain historical stored entries if a code is later disabled. Use authorized course-approved content only; do not ship unlicensed full CDT catalog.
- MUST support internal post-visit documentation. No patient-facing summary, prices, payments, claims or insurance estimates.
- MUST record audit events for clinically relevant modifications and corrections; no anti-cheating monitoring beyond necessary audit/access metadata.

## R08 — PDF evidence

- MUST allow a student to download a complete patient PDF at any time, even when parts are blank, including student name, patient name/identifier, generated timestamp, demographics/history, original radiographs with metadata, odontogram and legend, findings, periodontal chart/exams, visit history, vitals, notes, procedure codes and treatment plan.
- MUST include a separate record-change summary relative to the provisioned/published/reset baseline: inherited information versus student additions, modifications and removals. Newly created patients are identified as such.
- MUST not require selecting an assignment or completing every field; optional freeform title SHOULD be allowed, without adding an assignment subsystem.
- MUST enforce authorization for report generation and all included assets; filename should identify student and fictional patient safely.
- MUST verify on a long, realistic record that pages, images, chart and text print legibly and no data is silently omitted. Report generation must not alter patient data. No JSON grading export V1.

## R09 — Branding and navigation

- MUST have an original, professionally styled, low-clutter student-facing interface appropriate to managed Chromebook screens, usable at 1366 × 768 and browser zoom; provide accessible responsive alternatives where chart width demands it.
- SHOULD allow simple instructor-managed simulated clinic name and logo, with a CAL Dental Charting default. No custom theme builder in V1. Validate and protect logo upload; clear training-only label.
- MUST avoid copying the reference screenshots' exact proprietary artwork and UI.

## R10 — Nonfunctional acceptance

- 30 concurrent student users plus instructor; realistic test includes autosaves/edits and multiple simultaneous exports.
- Data remains correct across refresh, logout, device change, restart and container rebuild. Save acknowledgement and error states are visible. Do not silently lose work when disconnected.
- All state-changing requests and direct object lookups are server-validated and scoped; negative authorization tests cover patients, images, findings, exports and teacher routes. No live shared credentials or student identifiers in Git.
- Private LAN deployment; HTTPS via existing intranet reverse proxy where feasible (trusted cert), secrets external to repository, durable data/media volumes, database and media backups and tested restore.
- No third-party network dependency for normal use, no analytics, no real clinical data. Use fictional fixtures locally and in tests.
- Teacher UI and student charting workflow pass hands-on review by Kim before pilot.

## Deferred V2+ backlog

Pediatric/mixed charting, FDI toggle, embedded dentist recordings, optional replay settings, hint/reference engine, JSON export, automated grading/answer keys, teacher read-only inspection of student charts, appointment calendar, multi-instructor roles, enhanced branding, and optional school sign-in. These require separate scope decisions. 
