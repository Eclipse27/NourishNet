# User manual

## Signing in

**Production site** (https://nourishnet-delta.vercel.app): sign in with an account an
administrator created or approved. Review accounts (passwords are held privately by the
project owner, not in this repository):

| Role | Email | Lands on |
|---|---|---|
| Administrator | `admin@nourishnet.example` | `/app` |
| Dispatcher | `dispatcher@nourishnet.example` | `/app` |
| Donor kitchen (site D03) | `kitchen.d03@nourishnet.example` | `/m/donor` |
| Partner NGO (site N03) | `ngo.n03@nourishnet.example` | `/m/ngo` |
| Driver (van V04) | `driver.v04@nourishnet.example` | `/m/driver` |

New donors and NGOs use **Sign up**; the account stays *pending* until an admin approves
it under **Users**. Staff accounts are created by an admin with a temporary password
that must be changed at first sign-in. Demo accounts are switched off in production.

**Local development** (`APP_ENV` not `production`): the API also seeds demo accounts,
and the sign-in page offers a role picker. Every demo account is generic: no real
person or organisation is represented.

| Role | Email | Lands on |
|---|---|---|
| Dispatcher | `dispatch@demo.nourishnet.local` | `/app` |
| Donor kitchen (site D03) | `donor.d03@demo.nourishnet.local` | `/m/donor` |
| Partner NGO (site N03) | `ngo.n03@demo.nourishnet.local` | `/m/ngo` |
| Driver (van V04) | `driver.v04@demo.nourishnet.local` | `/m/driver` |
| Administrator | `admin@demo.nourishnet.local` | `/app` |

**Recorded runs** ("Open research view" on the sign-in page; no account, no API): read-only replays of the audited Phase D
scenarios 1-9. A banner always says `RECORDED RUN`; scans and confirmations are
simulated and nothing is stored.

## Donor kitchen (`/m/donor`)

1. **Post surplus**: food type, kg, hours since preparation, temperature, storage.
   The shelf-life model answers immediately (e.g. "Model shelf life 4.82 h").
2. The lot is allocated on the dispatcher's next run.
3. **Pickups** lists each drop from your site: NGO, kg, van and planned pickup time.
   Drops marked *No safe route* were held back: keep that food for your own use.
4. **Show label QR** for each planned drop and attach it to the container. The QR
   holds the shipment code and a secret token.

## Dispatcher (`/app`)

* **Overview**: KPIs (supply, allocated, delivered safe, held back, fairness, longest
  tour), verify-stage checks, and **Run pipeline**: open donations (live cycle) or any
  of scenarios 1-10, with two research flags. The measured server runtime is shown.
* **Donations**: lots in the run with shelf-life bars; posting on behalf of a donor;
  cancelling OPEN lots.
* **Allocation**: lot x NGO matrix. Select a cell for the PAPS weight, distance,
  margin, router outcome and the engine's explanation. Hatched cells were allocated
  but held back by the router.
* **Routes**: map (OpenStreetMap) with one line per van; stop timeline with arrival
  times, load and *spare after buffer* for each drop. Tick **Road geometry** to draw
  driven paths from the public OSRM server (falls back to straight lines).
* **Partners**: need met per NGO; edit daily demand or deactivate an NGO.
* **Traceability**: each shipment's hash-linked custody records, the scannable label
  QR, and **Re-check chain in this browser** (SHA-256 recomputed locally).
* **Alerts**: held-back drops, short shelf life, rejected candidates, failed checks,
  shift status, all derived from the current run.

## Driver (`/m/driver`)

1. The screen shows the next stop: pickup or drop, site, kg and (for drops) the spare
   minutes after the 60-min buffer.
2. Tap **Scan label**, allow the camera and point at the container label. Without a
   camera, type the code or token printed under the QR.
3. The API checks the token, your van and the order (pickup before drop) and appends a
   custody record. The next stop appears.

## Partner NGO (`/m/ngo`)

1. **Coming today** lists drops addressed to you with ETA; held-back drops are marked.
2. When a drop shows **DELIVERED**, check the food and tap **Confirm receipt**
   (optionally scan the label) or **Reject**. This writes the final custody record.

## Administrator

Same screens as the dispatcher, plus deletion of shipments that have no hand-offs.
