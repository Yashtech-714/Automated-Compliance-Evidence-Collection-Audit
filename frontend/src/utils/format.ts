export function formatPercentage(value: number): string {
  return `${Math.round(value)}%`;
}

export function formatConfidence(value: number): string {
  return `${Math.round(value * 100)}%`;
}

export function formatDate(value: string): string {
  return new Intl.DateTimeFormat('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  }).format(new Date(value));
}

export function classNames(...values: Array<string | false | undefined | null>): string {
  return values.filter(Boolean).join(' ');
}
