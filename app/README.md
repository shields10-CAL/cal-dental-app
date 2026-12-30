# CAL Dental Charting — platform preview 0.1

This is the first **main application foundation**, separate from the standalone `prototypes/odontogram` experiment. It follows the Django/PostgreSQL architecture in the repository's planning documents and uses the original prototype's visual palette. The chart and periodontal tabs deliberately contain placeholders. This is a home-lab preview, **not ready for classroom grading or real clinical use**.

## Run alongside the odontogram

The existing prototype stays on port **8787**; this app uses **8788**. The Compose project name is `cal-dental-platform`. It has its own PostgreSQL database and private media volumes; it does not read or modify the prototype's browser storage.

Requires Git, Docker Engine and Compose v2. From an existing repo checkout:

```bash
git pull --ff-only
cd app
```

Generate a local environment file **once**. Never commit it or change the database password on an established volume without coordinating PostgreSQL:

```bash
if [ ! -e .env ]; then
    (umask 077; {
     printf 'DENTAL_SECRET_KEY=%s\nPOSTGRES_PASSWORD=%s\n' "$(openssl rand -hex 32)" "$(openssl rand -hex 32)"
     printf 'DENTAL_BIND=127.0.0.1\nDENTAL_PORT=8788\nDENTAL_ALLOWED_HOSTS=localhost,127.0.0.1\n'
    } > .env)
fi
docker compose up -d --build
docker compose ps
```

The default loopback bind is intentional. For a trusted LAN preview, set `DENTAL_BIND` to the server's LAN IP (or `0.0.0.0` if necessary), add that address to `DENTAL_ALLOWED_HOSTS`, and allow the port only from the trusted subnet. Do not expose this preview to the public internet.

For Tobin's current home lab with rootless Docker as `homelab-engine`, from root:

```bash
cd /containers/cal-dental-app
git pull --ff-only
setfacl -R -m u:homelab-engine:rX app
cd app
if [ ! -e .env ]; then
    (umask 077; {
     printf 'DENTAL_SECRET_KEY=%s\nPOSTGRES_PASSWORD=%s\n' "$(openssl rand -hex 32)" "$(openssl rand -hex 32)"
     printf 'DENTAL_BIND=10.0.20.10\nDENTAL_PORT=8788\nDENTAL_ALLOWED_HOSTS=localhost,127.0.0.1,10.0.20.10\n'
    } > .env)
    chown homelab-engine:homelab-engine .env
    chmod 600 .env
fi
rdocker compose up -d --build
rdocker compose ps
```

The `rdocker` function must target the rootless socket, not the rootful daemon. If the host firewall is still using the previous Trusted VLAN policy, add a temporary narrow rule (inspect the rules first; do not duplicate an existing rule):

```bash
nft add rule inet homelab input iifname "eno1" ip saddr 10.0.10.0/24 ip daddr 10.0.20.10 tcp dport 8788 accept
```

Open **http://10.0.20.10:8788** from Trusted, not outside the LAN. This is temporary HTTP for synthetic home-lab data; configure TLS, secure cookies and exact hosts/origins before classroom use.

## First login and sample library

Wait for the app to be healthy. Create the instructor with an email and a password you choose (no default credentials):

```bash
# Replace docker with rdocker for rootless homelab usage.
docker compose exec app python manage.py createsuperuser
# Use the actual instructor email entered above, e.g. instructor@example.invalid:
docker compose exec app python manage.py seed_demo --instructor instructor@example.invalid
```

The optional seed command is additive: it creates four fictional patients at different stages and four **TRAIN-** practice procedure identifiers, not actual billing codes. No proprietary catalog or radiographs are included. Use your own authorized fictional/de-identified images. Seed before creating a roster or use Publish new patients on existing offices.

Sign in as the instructor. Open **Master patients**, review Morgan Rivera, and try entering record details, images or a dated visit. Chart and periodontal tabs show placeholders. The instructor uses the same record interface as students.

Create a class period in **Instructor**; import a UTF-8 roster CSV with these headers:

```csv
first_name,last_name,email
Example,Student,student@example.invalid
```

A one-time CSV downloads with temporary credentials. Refresh the teacher dashboard, then sign in as the student in another browser profile/private window and change their password. The student's office has independent copies of the teacher's master patients. A new master patient can be sent to selected student accounts using **Publish new patients**. Explicit resets/individual restores have a confirmation screen and archive the prior records.

## What is functional

- Local email/password accounts, mandatory temporary-password change, role-based navigation and scoped patient/image/report access.
- Patient directory with name or ID search, demographics/intake, medical history, independently owned records, dated encounters and keyboard-accessible forms.
- JPEG/PNG import (12 MB and 20 MP limits), category/acquisition/source/region metadata, authorized private viewing, zoom, rotation, brightness and contrast. The stored image is unchanged; ensure the file and its embedded metadata are already de-identified.
- Vitals, SOAP and freeform documentation; treatment plan and searchable instructor-managed procedure catalog; historical procedure descriptions retained.
- Instructor class/roster import, credential sheet, password reset, editable student details, master library, additive publishing, confirmed office reset and individual patient restore; archive snapshot history.
- Server-generated **draft PDF**, including patient and student identity, demographics/history, uploaded images, notes, treatment plan, baseline change summary and activity. Chart sections explicitly marked pending.
- Simulated clinic name settings, existing prototype-inspired theme, no third-party frontend assets.

## Known preview limitations

- Independent odontogram/periodontal prototype not integrated; no patient findings persisted in this app. PDF is explicitly a draft.
- Staff-managed clinic name only; logo upload and branding image validation remain open.
- Reset/restore snapshots are stored (including retained media paths), but archive recovery UI/management tooling, retention, patient archival and detailed per-field audit diffs remain to implement. **Use only disposable synthetic records.** No standalone patient deletion is exposed.
- Training procedure identifiers are placeholders; Kim must approve and supply authorized course codes and clinical terminology.
- Visits, treatment and history use provisional fields. No appointment calendar, hints, scoring, actual billing or classroom integration.
- Login rate limiting, HTTPS/CAL-specific hardening, upload limits at the reverse proxy, longer report/backup/restore exercises and 30-user PostgreSQL concurrency testing remain release gates. Not safe to present as a completed classroom application.

## Update and back up

```bash
git pull --ff-only
docker compose up -d --build
docker compose ps
docker compose logs --tail=80 app
```

The app migrates the database at startup; take a backup before upgrades involving schema changes. A normal `compose down` keeps named volumes. **Never run `compose down -v` on work you wish to preserve.** Back up the PostgreSQL database using `pg_dump` and corresponding private media volume together during a quiescent app window. The media volume contains files referenced by current records and archives; do not remove orphan files until a retention/recovery strategy is tested. Store `.env` securely outside the repo as part of recovery.

## Developer verification

Install `requirements.txt` in a Python 3.13 virtual environment. With `DENTAL_DEBUG=1`, development uses SQLite instead of PostgreSQL unless POSTGRES_HOST is set:

```bash
DENTAL_DEBUG=1 python manage.py migrate
DENTAL_DEBUG=1 python manage.py test office
DENTAL_DEBUG=1 python manage.py runserver
```

This preview was exercised using Django's test client (11 tests), an actual Chromium browser at 1366×768, and WeasyPrint PDF visual review. Browser walkthrough covered login, patient list and navigation, demographic update, SOAP visit, JPEG/PNG workflow using a synthetic PNG, viewing/rotation, PDF download and a roster import. The original prototype is unmodified. Docker runtime and PostgreSQL-specific transaction/load tests still require home-lab validation. No browser, npm, or development dependencies are needed in the runtime containers.
