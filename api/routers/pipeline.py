from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from api.db import get_db
from api.models import PipelineRun, User
from api.schemas import PipelineRunOut, PipelineRunRequest, PipelineRunSummary, ScenarioOut
from api.security import get_current_user, require_roles
from api.services import pipeline_service

router = APIRouter(tags=["pipeline"])


@router.get("/scenarios", response_model=List[ScenarioOut])
def list_scenarios():
    """The 10 canonical Phase D scenarios (src/pipeline/scenarios.py)."""
    from src.pipeline.scenarios import get_scenario
    out = []
    for i in range(1, 11):
        s = get_scenario(i)
        sup = [d.quantity_kg for d in s.donors]
        dem = [n.daily_demand_kg for n in s.ngos]
        out.append(ScenarioOut(
            id=i, scenario_id=s.scenario_id, description=s.description, num_donors=len(s.donors),
            num_ngos=len(s.ngos), num_vehicles=len(s.vehicles),
            total_supply_kg=round(sum(x for x in sup if x is not None), 2) if all(x is not None for x in sup) else None,
            total_demand_kg=round(sum(x for x in dem if x is not None), 2) if all(x is not None for x in dem) else None,
            road_disruption=list(s.road_disruption_pair) if s.road_disruption_pair else None,
            expects_validation_error=(i == 10)))
    return out


@router.post("/pipeline/run", response_model=PipelineRunOut, status_code=201)
def run_pipeline(body: PipelineRunRequest, db: Session = Depends(get_db),
                 user: User = Depends(require_roles("dispatcher"))):
    """Run Stage 1-4 synchronously. Validation failures are stored as status ERROR (HTTP 201)."""
    try:
        return pipeline_service.execute(db, body, user)
    except ValueError as exc:
        raise HTTPException(422, str(exc))
    except Exception as exc:  # PipelineError for open donations etc.
        from src.pipeline.contracts import PipelineError
        if isinstance(exc, PipelineError):
            raise HTTPException(409, str(exc))
        raise


@router.get("/runs", response_model=List[PipelineRunSummary])
def list_runs(limit: int = Query(20, ge=1, le=200), db: Session = Depends(get_db),
              user: User = Depends(get_current_user)):
    return db.query(PipelineRun).order_by(PipelineRun.id.desc()).limit(limit).all()


@router.get("/runs/latest", response_model=PipelineRunOut)
def latest_run(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    run = db.query(PipelineRun).filter(PipelineRun.status != "ERROR").order_by(PipelineRun.id.desc()).first()
    if run is None:
        raise HTTPException(404, "No successful pipeline run yet")
    return run


@router.get("/runs/{run_id}", response_model=PipelineRunOut)
def get_run(run_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    run = db.get(PipelineRun, run_id)
    if run is None:
        raise HTTPException(404, "Run not found")
    return run
