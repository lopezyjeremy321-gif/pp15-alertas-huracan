# PP15 · Bilingual hurricane alert bot with human approval + shelter board (DEMO)

A drill bulletin in **CAP 1.2** format becomes a plain-language message in **Spanish, English and Haitian Creole**; the code **refuses to send it** unless an authorized operator approved it, and also if an unauthorized role approved it or the text changed after approval. Sending is **simulated**, to test numbers only. Includes a role-based **shelter board** that works **offline** (PWA) and read-aloud messages.

Page: https://pp15-alertas-huracan.vercel.app/hurricane-alerts/ · Español: https://pp15-alertas-huracan.vercel.app/es/alertas-huracan/

> **This is a demo, not an operational system.** It never sends real alerts and never speaks for any authority. Storm "EJEMPLO", the bulletins, the "(demo)" shelters and the 809-555-01xx numbers are fictitious. Official information: **COE**, **INDOMET** (formerly ONAMET) and the **NHC**.

**Status: experiment (wave 3).** Before building the private version for resorts and free-trade zones, five interviews are required: plan in [N20](https://n20-continuidad-huracanes.vercel.app/hurricane-continuity/).

## Measured results (`verificacion/resultados.json`, `verificacion/pipeline.json`)
| Check | Result |
|---|---|
| Real NHC read (CurrentStorms.json + Atlantic RSS, 2026-12-02) | 0 active cyclones; "season runs June 1 through November 30" |
| Python scenario: 4 bulletins → 12 drafts | 12/12 attempts without approval blocked · **0 sends without approval** · send after editing an approved text: blocked |
| Simulated sends (test numbers only) | 42 · hash-chained audit log intact |
| Bulletin → simulated send | 0.55 ms max in Python; 0.5–0.6 s in the browser with clicks (criterion: < 5 min) |
| Browser drafts = Python | yes |
| Offline (service worker): page opens, saves, queues 1 change; queue empties when back online | yes |
| Accessibility (axe WCAG 2.2 AA + best practices; EN/ES, light/dark) | 0 violations |
| Mobile 390 px, no horizontal scroll · JS errors | yes · 0 |
| Tests | 18/18 OK |

## How to run
```
pip install -r requirements.txt
python scripts/demo_pipeline.py
python scripts/build_site.py
python scripts/verify_site.py
python -m unittest discover -s tests -t .
```

Documents: [capability statement](docs/CAPABILITY-STATEMENT.md) · [nota de capacidades](docs/CAPACIDADES.md)

Code MIT. Fonts under SIL Open Font License. Island outline: world-atlas 2.0.2 (ISC), Natural Earth data (public domain).

Jeremy López · Jeiperd Solutions · jeremy@jeiperdservices.com
