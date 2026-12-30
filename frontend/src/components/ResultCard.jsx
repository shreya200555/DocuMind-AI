export default function ResultCard({ title, items = [], accent = false }) {
  return (
    <section className="panel">
      <h2 className="panel-title">{title}</h2>
      {items.length ? (
        <ul className="mt-4 space-y-3">
          {items.map((item, index) => (
            <li key={index} className="flex gap-2.5 text-sm leading-6 text-muted">
              <span className={`mt-2 h-1.5 w-1.5 shrink-0 rounded-full ${accent ? 'bg-lavender' : 'bg-charcoal/40'}`} />
              {item}
            </li>
          ))}
        </ul>
      ) : <p className="mt-4 text-sm text-muted">No items identified.</p>}
    </section>
  )
}
