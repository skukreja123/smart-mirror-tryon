import type { Filter } from './fittingState'

const LABELS: Record<Filter, string> = {
  all: 'Everything',
  top: 'Tops',
  bottom: 'Bottoms',
  one_piece: 'Full outfits',
}

interface Props {
  filters: Filter[]
  current: Filter
  onSelect: (filter: Filter) => void
}

export function FilterTabs({ filters, current, onSelect }: Props) {
  return (
    <nav className="filters" aria-label="Type of clothing. Use up and down on the remote.">
      {filters.map((filter) => (
        <button
          key={filter}
          type="button"
          aria-pressed={filter === current}
          onClick={() => onSelect(filter)}
        >
          {LABELS[filter]}
        </button>
      ))}
    </nav>
  )
}
