/** Shows the customer where to stand. The demo provider relies on this position. */
export function BodyOutline() {
  return (
    <svg className="outline" viewBox="0 0 200 300" aria-hidden="true">
      <path d="M100 19c-12 0-17 9-17 21 0 9 4 16 9 20v5c-14 4-29 5-33 18-5 20-9 52-11 86 0 6 9 7 11 1l12-60c1 20 3 34 1 48-3 30-1 80 2 122 1 6 19 6 20 0l6-108 6 108c1 6 19 6 20 0 3-42 5-92 2-122-2-14 0-28 1-48l12 60c2 6 11 5 11-1-2-34-6-66-11-86-4-13-19-14-33-18v-5c5-4 9-11 9-20 0-12-5-21-17-21Z" />
    </svg>
  )
}
