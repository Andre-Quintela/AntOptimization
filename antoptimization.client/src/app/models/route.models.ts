export interface LocationDto {
  lat: number;
  lng: number;
}

export interface AcoParameters {
  alpha: number;
  beta: number;
  numberOfAnts: number;
  evaporationRate: number;
  iterations: number;
}

export interface AcoPreset {
  name: string;
  label: string;
  description: string;
  parameters: AcoParameters;
}

export interface AcoPresetsResponse {
  defaultPreset: string;
  presets: AcoPreset[];
}

export interface OptimizationRequest {
  locations: LocationDto[];
  startLocationIndex?: number;
  /** Omitido, o servidor escolhe a configuracao pelo tamanho da instancia. */
  acoParameters?: AcoParameters;
}

export interface OptimizationResponse {
  bestRouteOrder: number[];
  totalDistance: number;
  routeCoordinates: LocationDto[];
}

export interface IterationEvent {
  type: 'iteration';
  iteration: number;
  totalIterations: number;
  bestTourSoFar: number[];
  bestDistanceSoFar: number;
  antTours: number[][];
}

export interface VisualOptimizationResult {
  type: 'result';
  bestRouteOrder: number[];
  totalDistance: number;
  routeCoordinates: LocationDto[];
}

export type VisualEvent = IterationEvent | VisualOptimizationResult;

export interface AlgorithmResult {
  algorithm: string;
  bestRouteOrder: number[];
  totalDistance: number;
  executionTimeMs: number;
  routeCoordinates: LocationDto[];
  relativeGapPercent: number;
}

export interface CompareOptimizationResponse {
  results: AlgorithmResult[];
}
