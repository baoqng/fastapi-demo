// bloom-deps:

export function groupByFirstLetter(words: string[]): Record<string, string[]> {
  const result: Record<string, string[]> = {};

  for (const word of words) {
    let key: string;

    if (word.length === 0) {
      key = '#';
    } else {
      const firstChar = word[0].toLowerCase();
      if (firstChar >= 'a' && firstChar <= 'z') {
        key = firstChar;
      } else {
        key = '#';
      }
    }

    if (!Object.prototype.hasOwnProperty.call(result, key)) {
      result[key] = [];
    }
    result[key].push(word);
  }

  return result;
}