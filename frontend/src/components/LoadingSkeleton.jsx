export default function LoadingSkeleton({ lines = 3 }) {
  return (
    <div className="space-y-3" aria-label="Loading" role="status">
      {Array.from({ length: lines }).map((_, index) => (
        <div key={index} className="h-3 animate-pulse rounded-full bg-black/[0.06] dark:bg-white/[0.07]" style={{ width: `${100 - index * 12}%` }} />
      ))}
    </div>
  )
}
