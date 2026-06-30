// bloom-deps:

import { ServiceError } from './errors';

export function flattenObject(
  obj: Record<string, unknown>,
  separator: string,
  prefix: string = ''
): Record<string, unknown> {
  const result: Record<string, unknown> = {};

  if (obj === null || obj === undefined || typeof obj !== 'object') {
    return result;
  }

  for (const key of Object.keys(obj)) {
    const fullKey = prefix.length > 0 ? `${prefix}${separator}${key}` : key;
    const value = obj[key];

    if (
      value !== null &&
      value !== undefined &&
      typeof value === 'object' &&
      !Array.isArray(value)
    ) {
      const nested = flattenObject(value as Record<string, unknown>, separator, fullKey);
      for (const nestedKey of Object.keys(nested)) {
        result[nestedKey] = nested[nestedKey];
      }
    } else {
      result[fullKey] = value;
    }
  }

  return result;
}