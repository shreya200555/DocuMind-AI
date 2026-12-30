import { CircleHelp, Trash2 } from 'lucide-react'

export default function QuizCard({ quiz, onOpen, onDelete }) {
  return (
    <article className="panel">
      <div className="flex items-start gap-3">
        <span className="grid h-10 w-10 shrink-0 place-items-center rounded-xl bg-lavenderSoft text-lavender"><CircleHelp size={18} /></span>
        <div className="min-w-0 flex-1">
          <h3 className="truncate text-sm font-bold">{quiz.title}</h3>
          <p className="mt-1 text-xs capitalize text-muted">{quiz.difficulty} · {quiz.question_count} questions</p>
        </div>
        {onDelete && <button className="icon-button" aria-label={`Delete ${quiz.title}`} onClick={() => onDelete(quiz.id)}><Trash2 size={15} /></button>}
      </div>
      {onOpen && <button className="mt-4 w-full rounded-xl border border-black/[0.07] px-3 py-2 text-xs font-bold text-lavender dark:border-white/10" onClick={() => onOpen(quiz.id)}>Open quiz</button>}
    </article>
  )
}
