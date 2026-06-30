export class ServiceError extends Error {
  constructor(message: string, options?: { cause?: unknown }) {
    super(message, options);
    this.name = 'ServiceError';
  }
}

export function retryWithBackoff(attempt: number, baseMs: number, maxMs: number): number {
  if (Number.isNaN(baseMs) || Number.isNaN(maxMs)) {
    throw new RangeError('baseMs and maxMs must be positive');
  }

  if (baseMs <= 0 || maxMs <= 0) {
    throw new RangeError('baseMs and maxMs must be positive');
  }

  if (Number.isNaN(attempt)) {
    throw new RangeError('attempt must be positive');
  }

  if (attempt <= 0) {
    throw new RangeError('attempt must be positive');
  }

  const delay = baseMs * Math.pow(2, attempt - 1);
  return Math.min(delay, maxMs);
}