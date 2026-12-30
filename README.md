# CAL Dental Charting

An educational dental office simulation for CAL. Fictional patient records only; never use this software for real clinical care.

## Current milestone: isolated odontogram prototype

The first prototype is contained in [`prototypes/odontogram/`](prototypes/odontogram/README.md). It is a single container, without dependencies on the eventual Django/PostgreSQL application.

```bash
git clone https://github.com/shields10-CAL/cal-dental-app.git
cd cal-dental-app/prototypes/odontogram
docker compose up -d --build
```

Open `http://<home-lab-ip>:8787` on a trusted LAN. See the [prototype README](prototypes/odontogram/README.md) for configuration, limitations and testing. Never expose the unauthenticated prototype to the public internet.

## Planning documents

- [Charter](CHARTER.md)
- [Requirements](REQUIREMENTS.md)
- [Architecture](ARCHITECTURE.md)
- [Roadmap](ROADMAP.md)
- [Agent guidance](AGENTS.md)
