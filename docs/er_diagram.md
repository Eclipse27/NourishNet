# Entity-relationship diagram

Source of truth: `api/models.py` and the Alembic migration in `api/alembic/versions/`.

```mermaid
erDiagram
  USERS {
    int id PK
    string email UK
    string name
    string role "admin|dispatcher|donor|ngo|driver"
    string password_hash "PBKDF2-SHA256"
    string donor_id FK
    string ngo_id FK
    string vehicle_id FK
    bool is_active
  }
  DONORS {
    string id PK "e.g. DON_03"
    string code "D03"
    string name "generic label"
    string zone
    float lat
    float lon
    float capacity_kg
    bool is_active
  }
  NGOS {
    string id PK "e.g. REC_03"
    string code "N03"
    string name
    float lat
    float lon
    float storage_capacity_kg
    float daily_demand_kg
    float vulnerability_weight ">= 1.0"
    json accepted_categories
    bool is_verified
    bool is_active
  }
  VEHICLES {
    string id PK "VEH_01"
    string code "V01"
    float capacity_kg
    float max_shift_hours
    bool is_active
  }
  DONATIONS {
    int id PK
    string donor_id FK
    string food_category
    float quantity_kg
    float prepared_hours_ago
    float ambient_temp_c
    string storage_type
    float predicted_shelf_life_hours "Stage 1 model at post time"
    string status "OPEN|ALLOCATED|CLOSED|CANCELLED"
    int run_id FK
  }
  PIPELINE_RUNS {
    int id PK
    string source "scenario|custom|open_donations"
    string scenario_ref
    string status "SUCCESS|PARTIAL|FAILED|ERROR"
    float runtime_seconds "measured"
    json metrics
    json invariants
    json result "full serialized plan"
    json options "research flags used"
  }
  SHIPMENTS {
    int id PK
    string code UK "R12-S003"
    int run_id FK
    int donation_id FK
    string donor_id
    string ngo_id
    string vehicle_id
    float quantity_kg
    float shelf_life_hours
    float planned_pickup_min
    float planned_delivery_min
    float margin_min
    string status "PLANNED|HELD_BACK|PICKED_UP|DELIVERED|RECEIVED|REJECTED"
    string qr_token "secret printed in the label QR"
  }
  CUSTODY_EVENTS {
    int id PK
    int shipment_id FK
    int seq "unique per shipment"
    string event_type "POSTED|ALLOCATED|PICKED_UP|DELIVERED|RECEIVED|REJECTED"
    string actor
    string timestamp
    json details
    string prev_hash
    string hash "sha256(canonical(record incl. prev_hash))"
  }

  DONORS ||--o{ DONATIONS : posts
  DONORS ||--o{ USERS : "donor account"
  NGOS ||--o{ USERS : "ngo account"
  VEHICLES ||--o{ USERS : "driver account"
  PIPELINE_RUNS ||--o{ SHIPMENTS : produces
  PIPELINE_RUNS ||--o{ DONATIONS : allocates
  DONATIONS ||--o{ SHIPMENTS : "split into"
  SHIPMENTS ||--|{ CUSTODY_EVENTS : "hash chain"
  USERS ||--o{ PIPELINE_RUNS : "created_by"
```
