export default function App() {
  return (
    <main className="min-h-screen bg-ivory text-charcoal">
      <div className="mx-auto flex min-h-screen max-w-5xl items-center justify-center px-6">
        <section className="w-full rounded-[28px] border border-black/5 bg-white p-10 shadow-soft">
          <span className="inline-flex rounded-full bg-lavenderSoft px-3 py-1 text-xs font-bold text-lavender">
            DocuMind AI
          </span>
          <h1 className="mt-5 max-w-xl text-5xl font-semibold tracking-tight">
            Intelligent document understanding, grounded in every answer.
          </h1>
          <p className="mt-5 max-w-xl text-lg leading-8 text-muted">
            Upload documents, converse with your content, and generate summaries and assessments with source citations.
          </p>
        </section>
      </div>
    </main>
  )
}
