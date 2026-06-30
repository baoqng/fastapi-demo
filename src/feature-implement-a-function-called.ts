// bloom-deps:

export function debounceKey(
  map: Map<string, number>,
  key: string,
  ttlMs: number,
  now: number
): boolean {
  if (ttlMs < 0) {
    map.set(key, now);
    return true;
  }

  const lastCall = map.get(key);

  if (lastCall === undefined || now - lastCall >= ttlMs) {
    map.set(key, now);
    return true;
  }

  return false;
}