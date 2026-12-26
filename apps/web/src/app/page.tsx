import { ChatShell } from "@/components/chat-shell";

const PILLARS = [
  {
    title: "Approval before writes",
    body: "The model proposes; deterministic code validates, authorises and records every write action.",
  },
  {
    title: "Memory is not retrieval",
    body: "Tiered long-term memory stays separate from hybrid document RAG, with different deletion rules.",
  },
  {
    title: "Evaluated, not demoed",
    body: "Harbor-style golden tasks measure tool use, cost and forbidden actions before features count as done.",
  },
] as const;

export default function HomePage() {
  return (
    <main className="mx-auto flex w-full max-w-5xl flex-col gap-10 px-6 py-12">
      <header className="space-y-3">
        <p className="text-sm font-medium tracking-wide text-slate-500 uppercase">
          Month 1 · Foundations · Day 6
        </p>
        <h1 className="text-4xl font-bold tracking-tight">Z Personal Agent</h1>
        <p className="max-w-2xl text-base text-slate-600">
          A production-ready personal AI agent, built in public over 180 days. Today is the frontend
          shell: Next.js, strict TypeScript, Tailwind, ESLint, Prettier and Vitest.
        </p>
      </header>

      <ChatShell />

      <section aria-label="Design pillars" className="grid gap-4 md:grid-cols-3">
        {PILLARS.map((pillar) => (
          <article
            key={pillar.title}
            className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"
          >
            <h2 className="text-sm font-semibold">{pillar.title}</h2>
            <p className="mt-2 text-sm text-slate-600">{pillar.body}</p>
          </article>
        ))}
      </section>
    </main>
  );
}
