import { Brain } from 'lucide-react'

export default function Logo({ compact = false }) {
  return (
    <div className="flex items-center gap-2.5" aria-label="DocuMind AI">
      <span className="grid h-9 w-9 place-items-center rounded-xl bg-lavender text-white shadow-[0_7px_18px_rgba(136,117,217,.22)]">
        <Brain size={19} strokeWidth={2.2} />
      </span>
      {!compact && (
        <span className="text-[15px] font-bold tracking-tight">
          DocuMind <span className="text-lavender">AI</span>
        </span>
      )}
    </div>
  )
}
