// bloom-deps:

export function mergeIntervals(intervals: [number, number][]): [number, number][] {
  if (intervals.length === 0) {
    return [];
  }

  if (intervals.length === 1) {
    return [[intervals[0][0], intervals[0][1]]];
  }

  const sorted = [...intervals].sort((a, b) => a[0] - b[0]);

  const merged: [number, number][] = [];
  let current: [number, number] = [sorted[0][0], sorted[0][1]];

  for (let i = 1; i < sorted.length; i++) {
    const next = sorted[i];
    if (next[0] <= current[1]) {
      current = [current[0], Math.max(current[1], next[1])];
    } else {
      merged.push(current);
      current = [next[0], next[1]];
    }
  }

  merged.push(current);

  return merged;
}