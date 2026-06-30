// bloom-deps:

export function chunkArray<T>(arr: T[], size: number): T[][] {
  if (size <= 0) {
    throw new RangeError('size must be positive');
  }

  if (arr.length === 0) {
    return [];
  }

  const input = arr.slice();
  const result: T[][] = [];

  for (let i = 0; i < input.length; i += size) {
    result.push(input.slice(i, i + size));
  }

  return result;
}