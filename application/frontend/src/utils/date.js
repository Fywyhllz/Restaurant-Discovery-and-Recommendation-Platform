// API timestamps have no timezone; preserve their recorded date and time.
export function formatReviewTime(value) {
  if (!value) return '—'
  return String(value).replace('T', ' ').replace(/(\d{2}:\d{2}:\d{2})\.\d+$/, '$1')
}
