# CAL Dental Charting — Project Charter

**Version:** 0.1 (planning baseline)  
**Date:** December 29, 2026  
**Status:** Approved direction from requirements interview; clinical details pending instructor validation  
**Product owner:** CAL dental instructor (Kim)  
**Technical owner:** CAL computer science instructor / developer (Tobin)  

## 1. Purpose

CAL Dental Charting is a locally hosted, browser-based simulation of a dental office charting system for 11th- and 12th-grade students in CAL's career and technical education dental program. It replaces inaccessible or prohibitively expensive commercial software for classroom practice, not for real clinical use. Students should experience a professional workplace tool and develop transferable dental-assisting competencies.

The central product is a **persistent dental office sandbox**. It is not an assignment delivery system, an electronic health record for actual patients, or a diagnostic tool. Assessment instructions and grading can remain in Google Classroom; teachers create authentic learning tasks by preparing patients and providing case materials.

## 2. Educational objectives

Students will practice:
- Creating, finding, and maintaining patient records using realistic demographics and medical history.
- Receiving, importing, organizing, and viewing supplied digital radiographs and prior dental records.
- Recording and correcting existing restorations and clinical findings using tooth numbering, surfaces, and appropriate terminology.
- Listening to a simulated dentist's spoken findings and efficiently updating an existing chart.
- Recording periodontal observations and structured vitals.
- Translating rough clinical notes into formal documentation (provisionally SOAP), identifying billable procedures, and constructing a treatment plan.
- Exporting a complete patient record and evidence of their contributions for manual review.

The initial unit is anticipated to span approximately three to four 80-minute periods, with pacing controlled by the instructor.

## 3. Formative-to-summative workflow

| Activity | Instructor starting material | Student work |
|---|---|---|
| Formative 1: Intake | A fictional case, demographics, records and radiographs; an empty or incomplete record as appropriate | Enter patient and history, import and organize records |
| Formative 2: Clinical charting | A preloaded patient in the student's office, at a suitable stage of treatment | Record externally supplied spoken or written findings and update the odontogram/periodontal information |
| Formative 3: Documentation | A preloaded patient, examination findings and rough clinician notes | Record vitals, professional notes, procedures and treatment plan |
| Comprehensive summative | A new fictional patient case, records, radiographs and clinician findings | Complete the entire workflow independently |

All activities use the same professional interface. They are instructional patterns, not hard-coded assignment modes. Students work with persistent patients and may create new ones. Kim can direct students to particular patients or supply case materials externally. Students may correct their work and regenerate the full patient PDF. Kim grades manually in Google Classroom. No automated grading, hints or case-specific feedback in Version 1.

## 4. Design principles

1. **Authenticity:** use appropriate clinical language and common dental charting conventions. Avoid game mechanics, decorative rewards, and simulated clinical diagnosis.
2. **One coherent workflow:** the formative and summative experiences should look and behave alike.
3. **Ownership and isolation:** each learner has an independent office with multiple patients. Editing an identically named patient in one office must never modify someone else's records.
4. **Teacher simplicity:** an instructor can create, publish and restore patient templates, manage class rosters and reset workspaces without touching a terminal or editing a database.
5. **Reliable persistence:** progress survives logout, Chromebook restarts and normal container rebuilds.
6. **Evidence over automation:** clear, repeatable PDF exports distinguish inherited records from student contributions. Manual grading is sufficient.
7. **Practical accessibility:** keyboard and touchpad workflows, clear focus states, scalable illustrations, and readable status labels. Do not rely on color alone.
8. **Maintainability:** favor a simple modular application, established technologies, tests, understandable code and repeatable container deployment.
9. **Data safety:** only fictional patients and authorized, appropriately de-identified educational images. Never manage real clinical records. Keep student identity data private.
10. **Original interface:** Kim's screenshots and industry workflows guide functionality, not pixel-for-pixel replication or copying proprietary assets.

## 5. Version 1 scope

- Adult permanent dentition, Universal numbering (1–32).
- Original anatomical odontogram with identifiable teeth and roots, selectable individual surfaces, multiple simultaneous findings, explicit finding/treatment statuses, and clinician-validated markings.
- Pointer and keyboard charting; a dedicated periodontal charting workspace.
- Patient search, creation and edits; structured demographics and medical history; zero or many dated clinical encounters.
- JPEG/PNG radiograph import, categorization, metadata and basic viewer controls.
- Structured vitals, SOAP-style and freeform notes, treatment planning and searchable instructor-configurable procedure catalog.
- Local instructor account and 30 concurrent student users; class periods, CSV roster import, first-login password change, credential sheet and password resets.
- Persistent student-office provisioning from a teacher-maintained master patient library; additive publishing, individual patient restoration, individual or bulk office resets, and archived reset snapshots.
- Full patient PDF including student identity, patient details, radiographs, odontogram, findings, periodontal information, visits, notes, vitals, procedure codes, treatment plan and a record-changes section.
- Basic custom simulated clinic name and logo (proposed default: CAL Dental Charting; confirm branding with Kim).
- Local container deployment at CAL; test first on Tobin's home lab with fictional accounts and data.

## 6. Explicitly out of scope for Version 1

- Patient-facing after-visit summary, insurance estimates, prices, claims submission, payment processing and real patient care.
- Appointment scheduling/calendar.
- Pediatric/mixed dentition or FDI numbering toggle; retain extensible internal identifiers.
- Embedded dentist recordings, speech recognition, instructional hint engine, or automated feedback/grading.
- Assignment objects, synchronous class launches, student progress analytics, instructor read-only drill-down into student charts, and Google Classroom integration.
- JSON grading exports, multi-instructor roles, cloud deployment/public internet access, external sign-in, live imaging device integration and specialized imaging formats.
- Shipping a full proprietary dental procedure catalog without confirmed authorization.

## 7. Success criteria

Version 1 is ready for classroom pilot when:
- A teacher can create a class, import a roster, issue credentials, edit account information, reset passwords and provision offices without technical assistance.
- Two learners can open copies of the same fictional patient, make different edits, refresh/relogin, and retrieve only their own changes.
- New master patients can be distributed idempotently without overwriting existing student work; explicit restores/resets are confirmed and recoverable through archived snapshots.
- A student can complete each formative and the comprehensive workflow entirely in Chrome on a managed Chromebook using touchpad or keyboard.
- Each patient PDF remains complete and readable (including all uploaded radiographs and a consistent visual chart); it identifies additions, edits and deletions relative to the baseline where available.
- Kim confirms clinical vocabulary, numbering, chart orientation, surfaces, symbols/statuses, periodontal input, vitals and notes meet classroom expectations.
- A representative 30-user concurrent editing/export test passes without lost writes or cross-office leakage, and a backed-up deployment can be restored.
- Normal container rebuilds retain all records and media.

## 8. Clinical validation and references

Kim's planning document is the instructional reference: [Kim Charting App](https://docs.google.com/document/d/1Hzm5vFMXa8dAtTU12J2IWlvJ3j7tRrMP1rHSwdgAXUo/edit). Both embedded screenshots were reviewed: one shows multiview surfaces and mixed dentition with colored marks; the other shows anatomical teeth/roots, separate surface views and side panels for procedures. Version 1 borrows these workflow concepts, not the interface artwork or exact layout. The interview supersedes the original document's patient-facing summary requirement: the summary is internal only.

Industry workflow references:
- [Open Dental graphical chart](https://www.opendental.com/Manual/graphicaltoothchart.html)
- [Open Dental treatment entry](https://www.opendental.com/manual/entertreatment.html)
- [Open Dental periodontal chart](https://opendental.com/manual/perio.html)
- [Open Dental imaging metadata](https://opendental.com/manual/imageinfo.html)
- [ADA terminology licensing](https://www.ada.org/publications/ada-store-products/licensing-for-commercial-users)

Kim must validate clinical details before classroom release: required findings and restorations, symbols/colors and status labels, surface names, periodontal measurements, vitals, note conventions, radiograph types, examples and approved procedure codes. Universal numbering and adult-only scope are already decided for V1; reconfirm with Kim during prototype review.

## 9. Change control

The charter governs product scope. Keep the requirements and roadmap aligned when decisions change. Architecture choices are recorded separately and may evolve when testing justifies it. No feature should expand the scope of Version 1 without an explicit decision. Prototype and iterate on the odontogram before finalizing the remainder of the interface.
