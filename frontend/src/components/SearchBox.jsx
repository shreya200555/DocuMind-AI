import { Search } from 'lucide-react'

export default function SearchBox({ value, onChange, placeholder = 'Search', label = 'Search' }) {
  return (
    <div className="search-box">
      <Search size={16} aria-hidden="true" />
      <input
        type="search"
        value={value}
        onChange={event => onChange(event.target.value)}
        placeholder={placeholder}
        aria-label={label}
      />
    </div>
  )
}
