---
title: "Hurricane alert bot with human approval | Jeiperd"
description: "Demo, not operational: a drill CAP bulletin becomes alerts in Spanish, English and Haitian Creole, sent (simulated) after approval. Try the console."
url: "https://pp15-alertas-huracan.vercel.app/hurricane-alerts/"
lang: "en"
updated: "2026-12-04"
---

## Operator console: drill bulletin → approved message → simulated send

Load a bulletin from the fictitious scenario. The drafts are written from the bulletin's structured fields and the shelter board, never from free text. Approve each language with your name and role, then send. Try sending first without approval, or edit a text after approving it: the code blocks it.

### 1Bulletin

Drill bulletin (fictitious storm EJEMPLO)

****

### 2Operator and approval

Your name (operator) Role

### 3Drafts

#### Español
Español

#### English
English

#### Kreyòl ayisyen

Haitian Creole: needs review by a native speaker before any real use.
Kreyòl ayisyen

### 4Simulated outbox and audit log

Bulletin loaded → first simulated send: — · Simulated sends: 0

#### Outbox (simulated)

| Number (test) | Channel | Province | Language | Status |

#### Audit log (who, when, what)

| Time | Event | Who | Detail |

## Shelter board

Coordinators update occupancy and needs for their shelter; a provincial coordinator for the whole province; a viewer only reads. Changes stay in this browser. Without a connection, the page still opens and changes queue up. Roles here are a demo selector, not a login.

View as

## How it works

- Ingest: CAP 1.2 bulletins. The demo only accepts status Exercise or Test; a bulletin with status Actual is rejected by the code.
- Draft: deterministic templates per language from the alert level, provinces, bulletin ID and time, plus the shelters with space. No machine translation of free text, and no safety instructions of its own: every message points to COE, INDOMET and the NHC.
- Approve: only the crisis-manager and authorized-operator roles can approve. The approval stores who, when and the SHA-256 of the exact text.
- Send: refused without approval, with an unauthorized role, or if the text changed after approval. Only to the fictitious 809-555-01xx range. No WhatsApp, SMS or Telegram provider is connected.
- Board and offline: a service worker keeps the page available without a connection; updates are stored locally and queued.
- Accessibility: each message can be read aloud with the device's voices (Haitian Creole depends on the voices installed).

### What it never does

- Send real alerts or messages to anyone
- Speak for COE, INDOMET, the NHC or any authority, or use their logos
- Give safety instructions of its own that could contradict the authorities
- Process real bulletins into sendable messages
- Store real phone numbers or personal data

## Measured results

From verificacion/pipeline.json (scenario run in Python) and verificacion/resultados.json (browser check).

- **12**attempts without approval blocked
- **0**sends without approval
- **42**simulated sends (test numbers)
- **0.55**max ms, bulletin → simulated send (Python)
- **blocked**send after editing an approved text
- **0**accessibility violations (EN/ES, light/dark)
- **0.5**seconds, bulletin → approved → simulated send in the browser
- **yes**board opens and saves offline

## Status: an experiment

This is wave 3 of Jeremy's plan, as an impact experiment. Before building a private version for resorts and free-trade zones (crisis-manager approvals, closing checklist, facility status), five interviews must confirm that someone has the problem. The validation plan is public: [N20 · hurricane continuity validation](https://n20-continuidad-huracanes.vercel.app/hurricane-continuity/)

## Official channels (always check)

- [National Hurricane Center (NHC, NOAA)](https://www.nhc.noaa.gov/)
- [INDOMET, Dominican meteorological institute (formerly ONAMET; Law 19-24)](https://indomet.gob.do/)
- [COE, Dominican Emergency Operations Center](https://coe.gob.do/)

The COE address must be verified before any real use (see PENDIENTES.md).

### Documents

- [Capability statement (1 page, EN)](https://pp15-alertas-huracan.vercel.app/docs/CAPABILITY-STATEMENT.md)
- [Capability statement (1 page, ES)](https://pp15-alertas-huracan.vercel.app/docs/CAPACIDADES.md)

## Contact

[jeremy@jeiperdservices.com](mailto:jeremy@jeiperdservices.com) · [Book 15 minutes](https://cal.com/viralclip-studio/15min) · [GitHub](https://github.com/lopezyjeremy321-gif/pp15-alertas-huracan)

## Frequently asked questions

### Does this hurricane alert bot send real alerts to people's phones?

No. It is a demo, not an operational system: sending is simulated, only to the fictitious 809-555-01xx test range, and no WhatsApp, SMS or Telegram provider is connected. For official information, check COE, INDOMET and the NHC.

### Can an alert go out if nobody approves it or if the text is edited after approval?

No. The code refuses any send without approval, from an unauthorized role, or when the text changed after approval. In the fictitious scenario, 12 of 12 send attempts without approval were blocked.

### Who is allowed to approve a hurricane alert in the operator console?

Only the crisis-manager and authorized-operator roles. Each approval stores who approved, when, and the SHA-256 of the exact text, and the audit log shows who did what.

### Which languages does it write hurricane alerts in, and is the Haitian Creole ready to use?

Spanish, English and Haitian Creole, from deterministic templates with no machine translation of free text. The Haitian Creole version needs review by a native speaker before any real use.

### Does the shelter board still work without an internet connection?

Yes, the page still opens without a connection thanks to a service worker, and updates are stored locally and queued. In the demo, changes stay in that browser.

### Can it process a real NHC or INDOMET bulletin, or can my resort get a private version?

Not today. The demo only accepts CAP bulletins with status Exercise or Test and rejects Actual. A private version for resorts and free-trade zones would only be built after five interviews confirm the problem.

### What is a CAP 1.2 alert bulletin?

CAP, the Common Alerting Protocol, is an open XML format for sharing emergency alerts between systems. Version 1.2 is the one this demo reads, using its structured fields instead of free text.

### What is the difference between the Actual, Exercise and Test status in a CAP alert?

Actual marks a real alert for the public, Exercise is for drills and Test is for technical checks that should not be acted on. This demo only accepts Exercise or Test.

### Why does the demo refuse CAP bulletins marked Actual?

So it can never turn a real alert into a message ready to send. The rule lives in the code, not just in the instructions.

### What is the difference between a tropical storm watch and a tropical storm warning?

In the NHC's usage, a watch means tropical storm conditions are possible in the area, usually within 48 hours, and a warning means they are expected, usually within 36 hours. Always follow the official bulletin.

### Which bulletins does the fictitious hurricane scenario include?

Four drill bulletins for the invented storm EJEMPLO: a tropical storm watch, a tropical storm warning, a hurricane warning and the end of warnings. Together they produce 12 drafts, one per language.

### Is storm EJEMPLO in the demo a real storm?

No. EJEMPLO is invented, and so are its bulletins, dates and identifiers. No real historical hurricane was reproduced, to avoid confusion.

### Are the shelters on the map real hurricane shelters in the Dominican Republic?

No. All eight shelters are fictitious and marked demo; the coordinates only place a point in the province. Official shelters are published by the COE.

### What is INDOMET and is it the same as ONAMET?

INDOMET is the Dominican Institute of Meteorology. Law 19-24 created it to replace ONAMET, which is why the page says INDOMET, formerly ONAMET.

### What did the real NHC reading on the page show?

On December 2, 2026, the NHC feeds showed 0 active cyclones in the Atlantic and the message that the hurricane season runs from June 1 to November 30.

### Which NHC feeds does the hurricane alert demo read?

CurrentStorms.json and the Atlantic RSS feed index-at.xml, both public and without registration. The reading is passive and a dated copy is kept in the repository.

### Is the NHC data on the page updated live?

No, it is a copy read once on December 2, 2026. A script can read the feeds again, but the page does not refresh them on its own.

### Does the hurricane alert bot use ChatGPT or another AI to write messages?

No. It uses deterministic templates per language with no language model, because an invented sentence or a wrong translation is a real risk in an alert.

### What information goes into each hurricane alert message?

The alert level, the provinces, the bulletin identifier and time, and the shelters that still have space. Every message also says DEMO and points to the COE, INDOMET and NHC.

### Does the alert tell people to evacuate or where to go?

No. It gives no safety instructions of its own that could contradict the authorities; it refers people to the COE, INDOMET and NHC. A test rejects phrases like evacuate or go to.

### Why is a SHA-256 hash of the approved text stored?

Because any change to the text, even one character, gives a different hash. Comparing them lets the code block a message that was edited after approval.

### What is a hash-chained audit log and can it be altered?

Each entry includes the hash of the previous one, so changing or deleting an old entry breaks the chain and shows up on verification. It reveals tampering rather than making it impossible; in the demo the chain checked out intact.

### What roles can I pick in the operator console?

Crisis manager, authorized operator, drafter and viewer. Only the first two can approve; the drafter and viewer roles exist to show that the code blocks them.

### What happens if someone with the drafter role tries to send an alert?

The send is refused. In the browser check, a send attempted with the drafter role left 0 rows in the simulated outbox.

### Which phone numbers can the demo send to?

Only the fictitious test range 809-555-0100 to 0199, which belongs to no one. Any other number stops the send.

### Which messaging channels does the simulated outbox show?

WhatsApp, SMS and Telegram, assigned to test numbers by province and language. They are labels in a simulation: no provider is connected.

### How fast does a bulletin become a simulated alert?

At most 0.55 ms in the Python pipeline and about 0.5 to 0.6 seconds in the browser including the clicks. The target was under five minutes.

### When does a shelter show as almost full on the board?

When occupancy reaches 85% of its capacity. The other states are available, full and closed, and the map color changes with each one.

### Who can update a shelter's occupancy on the board?

Each shelter coordinator updates only their own shelter, a provincial coordinator updates those in their province, and a viewer can only read. In the demo the role is a selector, not a login.

### What needs can a shelter coordinator report on the board?

Water, medicine, food, sleeping mats and electricity, along with the current occupancy.

### Which provinces appear in the hurricane alert demo?

La Altagracia, Samaná, Puerto Plata, Santo Domingo and the Distrito Nacional, each with fictitious shelters and test numbers.

### What happens to shelter changes made offline when the connection comes back?

The queue empties when the connection returns. Since the demo has no server, nothing is actually synced to other devices; a real version would need a database.

### What is a service worker and why does the shelter board use one?

It is a browser script that can serve a saved copy of the page when there is no network. The board uses it so coordinators can still open it and log changes with poor connectivity.

### Can I install the hurricane alert demo as an app on my phone?

It is built as an installable web app with a manifest and a service worker, so most phone browsers offer to add it to the home screen.

### Can the alerts be listened to instead of read?

Yes, each message has a listen button that uses the device's own voices through the browser. Haitian Creole depends on which voices are installed.

### How was the hurricane alert page checked for accessibility?

With axe against WCAG 2.2 AA plus best practices, in English and Spanish, light and dark mode, with the console and board open: 0 violations. It also has no horizontal scroll on a 390 px phone.

### Is the hurricane alert bot open source?

Yes, the code is under the MIT license. The fonts are under the SIL Open Font License and the island outline comes from Natural Earth public domain data.

### How do I run the hurricane alert demo on my computer?

Install the requirements, run leer_nhc.py, demo_pipeline.py and build_site.py from the scripts folder, then the unit tests. The README lists the exact commands.

### How many automated tests does the hurricane alert project pass?

18 of 18. They cover, among other things, the refusal of Actual bulletins, the approval gate and that browser drafts match the Python ones.

### Why is the alert logic written both in Python and in the browser?

Python is the reference and the browser needs the same logic to work without a server. Tests compare both and the drafts matched in 12 cases plus the browser case.

### Why does the shelter map not use Google Maps or online map tiles?

The page must open offline and its security policy blocks third-party resources. So the island outline is drawn as SVG from Natural Earth data, with no external tiles.

### Does the hurricane alert demo store real phone numbers or personal data?

No. It uses only fictitious test numbers and invented shelters, and the board changes stay in your browser.

### Does the bot speak on behalf of the COE, INDOMET or the NHC?

No. It never speaks for any authority or uses their logos; it only refers people to them as the official sources.

### What would a private version for resorts and free-trade zones include?

The idea is approval by the crisis manager, a closing checklist and facility status. It is not built and depends on five interviews confirming the problem.

### What would be needed before this alert system could be used for real?

Written authorization from the responsible institution, a messaging provider with consent, a real database and real authentication. None of that exists in the demo.

### How do I try the operator console step by step?

Load a drill bulletin, enter your name and pick a role, approve each language and send. Try sending before approving or editing approved text to see the block.

### Does approving the Spanish alert also approve the English and Creole versions?

No. Each language has its own approve and send buttons, so every version needs its own approval.

### What does experiment, wave 3 mean on the hurricane alert page?

It is the third wave of Jeremy's project plan, built as an impact experiment. There is no proven buyer yet, so no price is published.

### Who built the hurricane alert demo and what experience does he claim?

Jeremy López of Jeiperd Solutions, an independent consultant in Santo Domingo Este. His capability note says he has no multilateral contracts or formal emergency management accreditation yet.

### Is there a capability statement I can share with my organization?

Yes, there is a one-page capability note in English and Spanish linked from the page, listing only what can be checked in public repositories.
