"use client";

import { useState } from "react";
import type { Topic } from "@/types";
import { X, AlertTriangle, Video } from "lucide-react";

interface Props {
  topic: Topic;
  mode: "lesson" | "review";
  onClose: () => void;
  onComplete: (answers: Record<string, string>) => Promise<void>;
}

export function LessonModal({ topic, mode, onClose, onComplete }: Props) {
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [submitting, setSubmitting] = useState(false);
  const [resultMsg, setResultMsg] = useState<string | null>(null);

  const activeVideo = topic.videos.find((v) => v.status === "approved" || v.status === "swapped") || topic.videos[0];
  const videoUsable = activeVideo && activeVideo.status !== "broken";

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      await onComplete(answers);
      setResultMsg("Session complete! Mastery & XP updated.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4">
      <div className="max-h-[90vh] w-full max-w-2xl overflow-y-auto rounded-2xl bg-white p-6 shadow-xl">
        <div className="flex items-start justify-between">
          <div>
            <span className="rounded-full bg-sky-100 px-2.5 py-0.5 text-xs font-bold uppercase text-sky-800">
              {mode === "review" ? "Spaced Review" : "Topic Lesson"}
            </span>
            <h2 className="mt-1 text-xl font-extrabold text-slate-900">{topic.title}</h2>
          </div>
          <button type="button" onClick={onClose} className="rounded-lg p-1 text-slate-500 hover:bg-slate-100">
            <X className="h-5 w-5" />
          </button>
        </div>

        <div className="mt-4 rounded-xl bg-slate-50 p-4 text-sm text-slate-700">
          <p className="font-bold text-slate-900">Key Concept</p>
          <p className="mt-1">{topic.explanation}</p>
        </div>

        <div className="mt-4 rounded-xl border border-slate-200 p-4">
          <div className="flex items-center gap-2 text-sm font-bold text-slate-900">
            <Video className="h-4 w-4 text-sky-600" /> Video Explanation
          </div>
          {videoUsable && activeVideo ? (
            <div className="mt-2">
              <p className="text-xs font-semibold text-slate-700">
                {activeVideo.title} — {activeVideo.channel_name} (Status: {activeVideo.status})
              </p>
              <div className="mt-2 aspect-video w-full overflow-hidden rounded-lg bg-slate-900">
                <iframe
                  className="h-full w-full"
                  src={`https://www.youtube.com/embed/${activeVideo.video_id}?start=${activeVideo.start_sec || 0}`}
                  title={activeVideo.title}
                  allowFullScreen
                />
              </div>
            </div>
          ) : (
            <div className="mt-2 flex items-center gap-2 rounded-lg bg-amber-50 p-3 text-xs font-medium text-amber-900">
              <AlertTriangle className="h-4 w-4 shrink-0 text-amber-600" />
              <span>
                This video needs a parent replacement or approval. You can still read the concept summary and complete the practice check below!
              </span>
            </div>
          )}
        </div>

        <form onSubmit={handleSubmit} className="mt-4 space-y-4">
          <p className="text-sm font-extrabold text-slate-900">Quick Practice Check</p>
          {topic.practice_questions.map((q) => (
            <div key={q.id} className="rounded-xl border border-slate-200 p-3">
              <p className="text-sm font-semibold text-slate-800">{q.prompt}</p>
              {q.options && q.options.length > 0 ? (
                <div className="mt-2 space-y-1.5">
                  {q.options.map((opt) => (
                    <label key={opt} className="flex items-center gap-2 text-sm text-slate-700">
                      <input
                        type="radio"
                        name={q.id}
                        value={opt}
                        checked={answers[q.id] === opt}
                        onChange={(e) => setAnswers((prev) => ({ ...prev, [q.id]: e.target.value }))}
                      />
                      {opt}
                    </label>
                  ))}
                </div>
              ) : (
                <input
                  type="text"
                  placeholder="Type your answer..."
                  value={answers[q.id] || ""}
                  onChange={(e) => setAnswers((prev) => ({ ...prev, [q.id]: e.target.value }))}
                  className="mt-2 w-full rounded-lg border border-slate-300 px-3 py-1.5 text-sm"
                />
              )}
              {q.hint && <p className="mt-1 text-xs text-slate-500">Hint: {q.hint}</p>}
            </div>
          ))}

          {resultMsg && (
            <div className="rounded-xl bg-emerald-50 p-3 text-sm font-bold text-emerald-800">{resultMsg}</div>
          )}

          <div className="flex justify-end gap-2">
            <button
              type="button"
              onClick={onClose}
              className="rounded-xl border border-slate-300 px-4 py-2 text-sm font-bold text-slate-700"
            >
              Close
            </button>
            <button
              type="submit"
              disabled={submitting}
              className="rounded-xl bg-brand-green px-4 py-2 text-sm font-bold text-white hover:bg-brand-greenDark"
            >
              {submitting ? "Saving..." : "Complete & Earn XP"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
