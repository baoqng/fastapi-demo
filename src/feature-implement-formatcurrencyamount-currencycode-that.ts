// bloom-deps:

export function formatCurrency(amount: number, currencyCode: string): string {
  if (!Number.isFinite(amount)) {
    throw new TypeError('amount must be a finite number');
  }

  const isNegative = amount < 0;
  const absAmount = Math.abs(amount);

  // Round half-away-from-zero to 2 decimal places
  const rounded = Math.round((absAmount + Number.EPSILON) * 100) / 100;

  // Format to exactly 2 decimal places, no thousands separator
  const formattedAmount = rounded.toFixed(2);

  if (isNegative) {
    return `-${currencyCode} ${formattedAmount}`;
  }

  return `${currencyCode} ${formattedAmount}`;
}