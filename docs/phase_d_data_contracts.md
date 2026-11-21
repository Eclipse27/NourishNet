# NOURISHNET — PHASE D: DATA CONTRACTS AND MODULE INTERFACES
## Specification of Typed Containers, Semantic Validation, and Error Handling

---

### Executive Summary

Phase D implements strict data contracts (`src/pipeline/contracts.py`) between Predictive Intelligence (Phase A), PAPS 2.0 Fair Food Allocation (Phase B), and PA-VRP Vehicle Routing (Phase C). These contracts enforce compile-time and runtime type integrity, physical bounds verification, semantic validation, and explicit causal exception propagation.

---

### 1. Exception Hierarchy

All pipeline exceptions inherit from `PipelineError` to prevent unhandled crashes and ensure structured error reporting:

```mermaid
classDiagram
    class Exception
    class PipelineError {
        +str message
    }
    class SchemaValidationError {
        +str field_name
        +Any invalid_value
        +str message
    }
    class PredictionInferenceError {
        +str model_name
        +str message
    }
    class AllocationContractError {
        +str cycle_id
        +str invariant_breached
    }
    class RoutingContractError {
        +str plan_id
        +str invariant_breached
    }

    Exception <|-- PipelineError
    PipelineError <|-- SchemaValidationError
    PipelineError <|-- PredictionInferenceError
    PipelineError <|-- AllocationContractError
    PipelineError <|-- RoutingContractError
```

---

### 2. Input Contracts Specification

#### 2.1 `DonorInput` Contract

| Field | Type | Required | Constraints / Validation Rule | Description |
| :--- | :--- | :--- | :--- | :--- |
| `donor_id` | `str` | Yes | Non-empty, unique | Unique identifier (e.g., `DON_01`) |
| `name` | `str` | Yes | Non-empty | Human-readable donor location name |
| `lat` | `float` | Yes | $-90.0 \le \text{lat} \le 90.0$ | Latitude coordinate (WGS84) |
| `lon` | `float` | Yes | $-180.0 \le \text{lon} \le 180.0$ | Longitude coordinate (WGS84) |
| `food_category` | `str` | Yes | Member of `FoodCategory` taxonomy | `Cooked_Meals`, `Dairy_Paneer`, `Bakery_Pastry`, `Fresh_Produce`, `Packaged_Pantry` |
| `dietary_type` | `str` | No (default `"Any"`) | Member of `DietaryType` | `Vegetarian`, `Non_Vegetarian`, `Vegan`, `Halal`, `Any` |
| `quantity_kg` | `Optional[float]` | No (default `None`) | $\ge 0.0$ and finite if provided | Measured donation batch. If `None`, estimated by Stage 1 Surplus model |
| `preparation_time_hours_ago` | `float` | No (default `0.0`) | $\ge 0.0$ | Elapsed time since food preparation/cooking |
| `ambient_temp_c` | `float` | No (default `30.0`) | $-10.0 \le T \le 55.0$ | Observed environmental ambient temperature |
| `storage_type` | `str` | No (default `"Insulated Container"`) | `"Ambient Storage"`, `"Insulated Container"`, `"Refrigerated Carrier"` | Active container method during staging |
| `reported_shelf_life_hours` | `Optional[float]` | No (default `None`) | $> 0.0$ if provided | Operator-certified shelf life. If `None`, inferred by Arrhenius model |
| `requires_cold_chain` | `bool` | No (default `False`) | Boolean | Flag requiring temperature-controlled carrier |
| `minimum_drop_size_kg` | `float` | No (default `5.0`) | $> 0.0$ | Minimum viable delivery parcel threshold |
| `raw_features` | `Optional[Dict]` | No | Must map to trained model feature keys | Optional historical lags/weather for ML surplus inference |

#### 2.2 `NGOInput` Contract

| Field | Type | Required | Constraints / Validation Rule | Description |
| :--- | :--- | :--- | :--- | :--- |
| `ngo_id` | `str` | Yes | Non-empty, unique | Unique recipient charity node identifier (e.g., `REC_01`) |
| `name` | `str` | Yes | Non-empty | Registered shelter / care home name |
| `lat` | `float` | Yes | $-90.0 \le \text{lat} \le 90.0$ | Latitude coordinate (WGS84) |
| `lon` | `float` | Yes | $-180.0 \le \text{lon} \le 180.0$ | Longitude coordinate (WGS84) |
| `daily_demand_kg` | `Optional[float]` | No (default `None`) | $\ge 0.0$ and finite if provided | Verified beneficiary demand. If `None`, inferred by Demand model |
| `storage_capacity_kg` | `float` | Yes | $> 0.0$ and finite | Physical on-site dry/cold storage capacity |
| `current_inventory_kg` | `float` | No (default `0.0`) | $0.0 \le \text{inventory} \le \text{storage\_capacity}$ | Existing unconsumed food on site |
| `vulnerability_weight` | `float` | No (default `1.0`) | $\ge 1.0$ (typically $[1.0, 2.0]$) | Demographic beneficiary priority score |
| `accepted_categories` | `List[str]` | No (default all) | Subset of `FoodCategory` | Food types acceptable to facility |
| `accepted_dietary` | `List[str]` | No (default all) | Subset of `DietaryType` | Dietary guidelines observed |
| `is_verified` | `bool` | No (default `True`) | Boolean | FSSAI / legal verification status |
| `is_active` | `bool` | No (default `True`) | Boolean | Current operational status |

#### 2.3 `VehicleInput` Contract

| Field | Type | Required | Constraints / Validation Rule | Description |
| :--- | :--- | :--- | :--- | :--- |
| `vehicle_id` | `str` | Yes | Non-empty, unique | Transport fleet identifier (e.g., `VEH_01`) |
| `name` | `str` | Yes | Non-empty | Vehicle model description (e.g., `"Tata Ace 250kg"`) |
| `capacity_kg` | `float` | Yes | $> 0.0$ and finite | Maximum legal cargo payload limit |
| `max_shift_hours` | `float` | No (default `8.0`) | $> 0.0 \le 12.0$ | Modelled eight-hour driver shift constraint |
| `speed_kmh` | `float` | No (default `25.0`) | $> 0.0$ | Urban traffic average speed |
| `depot_node_id` | `str` | No (default `"DEPOT_01"`) | Matches valid depot node | Starting and terminal base depot |

---

### 3. Stage-Wise Output Contracts & Invariant Bounds

```mermaid
flowchart LR
    A["Stage 1 Outputs<br/>effective_quantity_kg<br/>effective_shelf_life_hours<br/>effective_demand_kg"] --> B["Stage 2 Outputs<br/>allocations: List[AllocationRecord]<br/>total_allocated_kg<br/>jains_fairness_index"]
    B --> C["Stage 3 Outputs<br/>routes: List[VehicleRoute]<br/>total_delivered_kg<br/>remaining_margins"]
    C --> D["Stage 4 Invariant Assertions<br/>• Mass Conservation<br/>• Zero Perishability Violations<br/>• Zero Capacity Overflows<br/>• 8-Hour Shift Compliance"]
```

#### 3.1 Provenance Contract (`PredictionProvenance`)
Every ML prediction generated during Stage 1 must include scientific disclosure metadata:
- `model_name`: String identifier of trained regressor.
- `model_class`: Scikit-learn estimator class name.
- `target_variable`: Predicted continuous variable.
- `provenance`: Dataset source description.
- `is_synthetic_benchmark`: Boolean flag (`True` for Arrhenius simulation; `False` for commercial retail data).
- `scientific_disclosure`: Mandatory scientific disclaimer.
- `reported_r2_metric`: Offline verified test $R^2$ score.

---

### 4. Semantic Validation Rules & Error Handling

1. **Duplicate Key Rejection:** Submitting duplicate donor, NGO, or vehicle IDs raises an immediate `SchemaValidationError`.
2. **Physical Boundary Enforcement:** Coordinates outside $[-90, 90]$ or $[-180, 180]$, negative quantities, or storage overflows ($\text{inventory} > \text{capacity}$) abort execution before model inference.
3. **Graceful Degraded Fallbacks:** In the absence of specific ML lag features or missing model checkpoints, the pipeline falls back to verified deterministic physical decay formulas and canonical empirical averages without raising fatal crashes.

