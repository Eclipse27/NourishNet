# Limitations and future work

The site's Limitations page shows the same list with numbers read from the CSVs.

| # | Limitation | Status | Next step |
|---|---|---|---|
| L1 | No field trial: 9 designed scenarios on 17 sites; no food was moved. | open | Pilot with one campus kitchen and two NGOs, logging real hand-off times. |
| L2 | Shelf-life model is trained on its own synthetic formula (R² 0.999 in distribution; leave-bakery-out MAE 18.76 h, R² -500.2). | open | Sensory or microbial shelf-life measurements for the most donated dishes. |
| L3 | Surplus forecasting is weak (best R² 0.0966, WAPE 85.58%). Declared quantities are used instead. | open | Donor-side leftover logging. |
| L4 | Safety comes from the router (FCFS + PA-VRP 2,255 kg safe vs PAPS + PA-VRP 1,867.94, both 0 past margin). | open | Present allocator and router as separate contributions. |
| L5 | Starvation boost has no measured effect (Jain 0.9521 -> 0.9520 without β). | open | Longer horizons, or drop the term. |
| L6 | Live operations: the app now runs the pipeline through FastAPI and records QR hand-offs in a hash-chained log. No GPS or vehicle telemetry; route times are planned, not measured. | partly addressed | Driver GPS pings and actual arrival times in the custody log. |
| L7 | Shift limit checked after routing in the audited runs. Opt-in flag now enforces it during insertion; the live dispatch screen enables it by default. | partly addressed | Re-run the study with the flag on (`results/v2/shift_enforced`: no change on scenarios 1-9). |
| L8 | `min_drop_size_kg` was defined but unused. Now an opt-in flag (+75.15 safe kg, -0.1428 summed Jain on scenarios 1-9). | partly addressed | Decide a policy with partner NGOs. |
| L9 | Nearest-neighbour baselines were not bit-for-bit reproducible (Python set order). | fixed (release audit) | Ties are now broken by request id. Deterministic rerun in `results/v2/deterministic_baselines/`; FCFS+NN and HPF+CW match the committed audit, Prop+NN differs (1,110.88 vs 1,058.88 kg safe). Committed audit files left unchanged. |
| L10 | PA-VRP leaves food on the table: OR-Tools under the same safety rule serves 2,214.65 kg vs 1,867.94. | open | Add a local-search improvement phase, or use a VRPTW solver for routing. |
| L11 | PAPS stalls on large candidate pools (first-round minimum-drop rule; ~98 of ~6,052 kg allocated at 250 sites). | open | Limit each lot to the k nearest eligible NGOs, or apply the rule after redistribution. |
| L12 | Custody chain is tamper-evident, not tamper-proof: someone with database write access can rewrite a whole chain consistently. | open | Periodically anchor the latest hashes externally (signed daily digest). |
| L13 | Recorded-runs mode trusts a role cookie. It only exposes public recorded data and cannot reach the API, but it is not authentication. | by design | Disable with a flag in deployments that do not want a public demo. |
| L14 | The JWT is shared between web and API via `JWT_SECRET`; there is no refresh token or revocation list. | open | Short-lived access tokens with refresh, or opaque sessions. |
| L15 | Demand forecasting uses retail pastry sales as a stand-in for NGO demand; NGO profiles come from UK food banks. | open | Partner NGO intake records for Chennai. |
