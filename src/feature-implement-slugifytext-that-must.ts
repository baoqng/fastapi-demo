// bloom-deps:

export function slugify(text: string): string {
  const lowercased = text.toLowerCase();
  const stripped = lowercased.replace(/[^a-z0-9 -]/g, '');
  const spacesReplaced = stripped.replace(/ +/g, '-');
  const collapsedHyphens = spacesReplaced.replace(/-{2,}/g, '-');
  const trimmed = collapsedHyphens.replace(/^-+|-+$/g, '');
  return trimmed;
}