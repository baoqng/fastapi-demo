export function roundToNearest(value: number, step: number): number {
  if (step === 0) {
    return value;
  }
  const result = Math.round(value / step) * step;
  return result === 0 ? 0 : result;
}