# Use cases

```mermaid
flowchart LR
  D((Donor)):::a
  S((Dispatcher)):::a
  V((Driver)):::a
  N((NGO)):::a
  A((Admin)):::a
  R((Reviewer / visitor)):::a

  D --- UC1[Post surplus lot]
  D --- UC2[See predicted shelf life]
  D --- UC3[Print / show label QR]
  D --- UC4[Track pickups]
  S --- UC5[Run pipeline: scenario, custom or live]
  S --- UC6[Inspect allocation matrix and reasons]
  S --- UC7[Inspect routes, spare after buffer, map]
  S --- UC8[Manage NGOs: demand, active]
  S --- UC9[Verify custody chains]
  S --- UC10[Review alerts from the verify stage]
  V --- UC11[Follow route stop by stop]
  V --- UC12[Scan label at pickup and drop]
  N --- UC13[See incoming food]
  N --- UC14[Confirm or reject receipt]
  A --- UC15[Everything above + delete shipments]
  R --- UC16[Read showcase pages, all numbers from audited CSVs]
  R --- UC17[Browse recorded runs read-only, no API]
  classDef a fill:#fff,stroke:#111418
```

| Id | Actor | Precondition | Main flow | Result |
|---|---|---|---|---|
| UC1 | Donor | signed in (live) | Post surplus form -> `POST /donations` | Lot OPEN with Stage 1 shelf-life estimate |
| UC5 | Dispatcher | open donations, active NGOs and vans | Overview -> Run pipeline | Run stored; shipments PLANNED or HELD_BACK; custody POSTED, ALLOCATED |
| UC12 | Driver | shipment on own van, PLANNED | Scan label QR (or type token) | PICKED_UP, then DELIVERED; custody records appended |
| UC14 | NGO | shipment to own NGO, DELIVERED | Confirm receipt (optional scan) | RECEIVED or REJECTED; custody record appended |
| UC9 | Dispatcher | any shipment | Traceability -> re-check | Browser and server both recompute SHA-256 links |
| UC17 | Visitor | none | Sign-in -> Browse recorded runs | Read-only, labelled RECORDED RUN |
