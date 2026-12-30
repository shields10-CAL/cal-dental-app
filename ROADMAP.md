# CAL Dental Charting — Development Roadmap

**Baseline:** 0.1 | December 29, 2026  
Milestones are gates, not calendar promises. Maintain CHARTER.md as scope authority.

## 0. Discovery and clinical validation

- Confirm charter and architecture with Tobin.
- Review Kim's exemplar screenshots and collect course-approved clinical reference materials.
- Agree adult tooth numbering/orientation, surface names, findings and statuses, periodontal fields, vitals and notes.
- Obtain synthetic or authorized de-identified radiograph examples and a small authorized procedure list.
- Confirm deployment hostname, HTTPS approach, roster import handling and archive retention before pilot.

## 1. Prototype: odontogram first

- Build original anatomical permanent dentition illustrations and tooth/surface selection.
- Demonstrate one or multiple surface findings, multiple independent findings on a tooth and distinct existing/finding/planned/completed display states.
- Verify keyboard navigation, touchpad usability, legibility at Chromebook resolution, and a clear selected-tooth panel.
- Prototype periodontal keyboard-entry concept and report rendering of the same chart state.
- Iterate with Kim; capture a small set of test fixtures that she validates.
- Deploy prototype on Tobin's home lab using fictional data. It may use temporary test state, explicitly not production records.

**Gate:** Kim agrees that chart interactions, orientation, surface semantics, symbols and outputs teach the intended workflow. No final visual design before this gate.

## 2. Application foundation

- Establish GitHub repo, Django modular project, PostgreSQL, Docker Compose, environment examples, checks and development workflow.
- Implement local accounts, role isolation, roster upload, temporary-password flow and password reset.
- Implement master and student office models, baseline snapshots and secure media storage; create isolation and lifecycle tests first.
- Implement core patient searching, creation, demographics/history and dated visits.
- Document deployment, backup/restore and developer setup.

**Gate:** Independent patient data remains correct through concurrent edits, session changes and container rebuilds.

## 3. Clinical workspace

- Integrate validated odontogram with persisted findings, treatment status and correction history.
- Implement validated periodontal exam interface.
- Add image upload/metadata/viewer and secure access; add vitals, SOAP and freeform notes.
- Implement teacher-configurable procedure catalog and encounter treatment planning.

**Gate:** A fictional patient can progress from intake through a complete exam and internal visit documentation.

## 4. Instructor workflows and report

- Build friendly master library management, class lists, account editor, optional clinic branding, new-patient publishing, explicit patient restore and selected-office resets.
- Add archived snapshots and admin recovery, audit metadata and conflict-safe operations.
- Implement complete patient PDF with baseline change report, chart, all images and documentation.
- Exercise long-record PDF examples and confirm print/readability from a Chromebook.

**Gate:** Kim can operate the core app without developer intervention, reset safely, and assess all four learning activities through exports.

## 5. Home lab staging and CAL pilot

- Deploy current supported pinned images/dependencies and apply migrations safely.
- Run tests including 30-concurrent-student scenarios, direct-link isolation checks, upload validation, PDF correctness and data restore.
- Check keyboard and touchpad UI on Chromebook; test managed browser download behavior.
- Review sample formative and summative paths with Kim.
- Back up both database and media; document recovery, version upgrade and rollback.
- Push a reviewed tagged release to GitHub; CAL server pulls and rebuilds using Docker Compose or Portainer.
- Pilot one class period. Capture instructor/student feedback and fix blockers before broad classroom use.

## 6. Version 1 maintenance

- Prioritize bug fixes, terminology accuracy, performance and ease of use over new features.
- Keep dependencies patched, release changes documented, and data migrations/restore paths tested.
- Use GitHub issues for defects and requests; use version tags and release notes.

## V2+ options (not commitments)

- Pediatric/mixed dentition and FDI numbering display.
- Optional instructional references/hints and teacher-controlled differentiation.
- Embedded prerecorded clinician dictation, replay controls.
- JSON exports / objective answer keys / automated grading.
- Read-only instructor access to student charts, progress views.
- Appointment calendar and multi-instructor support.
- Expanded branding, additional imaging formats, optional school-auth integration.

Reassess priority with Kim after the initial pilot; do not introduce these during V1 unless charter changes are explicitly approved.
