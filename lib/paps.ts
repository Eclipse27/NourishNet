// Mirror of PAPS2AllocationEngine.calculate_paps_weight (src/allocation/engine.py).
export function papsWeight(p: number, F: number, S: number, dKm: number, rslH: number,
  { alpha = 1.0, gamma = 1.5, beta = 0.5, kappa = 0.25 } = {}) {
  const v = Math.pow(Math.max(1.0, p), alpha);
  const debt = Math.pow(Math.max(0.05, 1.0 - F), gamma);
  const starve = 1.0 + beta * S;
  const friction = Math.exp(-kappa * (dKm / Math.max(1.0, rslH)));
  return { w: v * debt * starve * friction, v, debt, starve, friction };
}
