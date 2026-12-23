import Link from "next/link";

export default function HomePage() {
  return (
    <div className="grid gap-6 md:grid-cols-2">
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <span className="inline-block rounded-full bg-emerald-100 px-3 py-1 text-xs font-bold text-emerald-800">
          Parent Control Center
        </span>
        <h1 className="mt-3 text-2xl font-extrabold text-slate-900">
          Turn School Textbooks into Structured, Calm Habit Loops
        </h1>
        <p className="mt-2 text-sm text-slate-600">
          Upload syllabi or chapters, approve or swap recommended videos (like Mathantics), tune daily study minutes, and track mastery without punitive stress.
        </p>
        <Link
          href="/parent"
          className="mt-5 inline-block rounded-xl bg-slate-900 px-4 py-2.5 text-sm font-bold text-white hover:bg-slate-800"
        >
          Open Parent Portal
        </Link>
      </div>

      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <span className="inline-block rounded-full bg-sky-100 px-3 py-1 text-xs font-bold text-sky-800">
          Student Learning Path
        </span>
        <h2 className="mt-3 text-2xl font-extrabold text-slate-900">
          Bite-Sized Lessons, Streak Savers & Friendly Leagues
        </h2>
        <p className="mt-2 text-sm text-slate-600">
          Work through 5–15 minute topic nodes, clear spaced-repetition review queues, earn XP and gems, and redeem parent rewards.
        </p>
        <Link
          href="/student"
          className="mt-5 inline-block rounded-xl bg-brand-green px-4 py-2.5 text-sm font-bold text-white hover:bg-brand-greenDark"
        >
          Start Student Path
        </Link>
      </div>
    </div>
  );
}
