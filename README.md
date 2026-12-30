# CAL Dental Charting

An educational dental office simulation for CAL. Fictional patient records only; never use this software for real clinical care.

## Main platform preview

The [main application](app/README.md) is a Django/PostgreSQL foundation with a patient directory, intake/history, imaging, visits, notes, treatment plan, instructor tools and draft report. Dental and periodontal charts are explicitly pending integration. The app is independently deployed on port **8788**; follow its README for environment setup, first login, sample data and rootless Docker instructions.

## Standalone odontogram prototype

The first prototype remains isolated in [`prototypes/odontogram/`](prototypes/odontogram/README.md). It is a single container, without dependencies on the main application. Continue to iterate on the original interactive charts independently.

```bash
git clone https://github.com/shields10-CAL/cal-dental-app.git
cd cal-dental-app/prototypes/odontogram
docker compose up -d --build
```

Open `http://<home-lab-ip>:8787` on a trusted LAN. See the prototype README for configuration, limitations and testing. Never expose the unauthenticated prototype to the public internet.

## Planning documents

- [Charter](CHARTER.md)
- [Requirements](REQUIREMENTS.md)
- [Architecture](ARCHITECTURE.md)
- [Roadmap](ROADMAP.md)
- [Agent guidance](AGENTS.md)
