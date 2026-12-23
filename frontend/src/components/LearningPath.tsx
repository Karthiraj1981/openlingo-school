"use client";

import type { Chapter, Topic } from "@/types";
import { CheckCircle2, Lock, RotateCcw, Play } from "lucide-react";

interface Props {
  chapters: Chapter[];
  onSelectTopic: (topic: Topic, mode: "lesson" | "review") => void;
}

export function LearningPath({ chapters, onSelectTopic }: Props) {
  return (
    <div className="space-y-6">
      {chapters.map((ch) => (
        <section key={ch.id} className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="flex items-center justify-between border-b border-slate-100 pb-3">
            <h2 className="text-lg font-extrabold text-slate-900">{ch.title}</h2>
            {ch.is_locked && (
              <span className="inline-flex items-center gap-1 rounded-full bg-slate-100 px-2.5 py-1 text-xs font-semibold text-slate-600">
                <Lock className="h-3.5 w-3.5" /> Locked by Parent
              </span>
            )}
          </div>

          <div className="mt-4 flex flex-col items-center gap-3">
            {ch.topics.map((topic, idx) => {
              const disabled = ch.is_locked || topic.is_locked;
              const mastered = topic.mastery_score >= 80;
              return (
                <div
                  key={topic.id}
                  style={{ transform: `translateX(${((idx % 3) - 1) * 28}px)` }}
                  className="w-full max-w-md"
                >
                  <button
                    type="button"
                    disabled={disabled}
                    onClick={() => onSelectTopic(topic, topic.needs_review ? "review" : "lesson")}
                    className={`flex w-full items-center justify-between rounded-2xl border-2 p-4 text-left transition ${
                      disabled
                        ? "cursor-not-allowed border-slate-200 bg-slate-50 opacity-60"
                        : topic.needs_review
                        ? "border-amber-400 bg-amber-50 hover:bg-amber-100"
                        : mastered
                        ? "border-emerald-500 bg-emerald-50 hover:bg-emerald-100"
                        : "border-sky-400 bg-white hover:bg-sky-50"
                    }`}
                  >
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="text-sm font-extrabold text-slate-900">{topic.title}</span>
                        {mastered && <CheckCircle2 className="h-4 w-4 text-emerald-600" />}
                      </div>
                      <p className="mt-0.5 text-xs text-slate-600">
                        {topic.estimated_minutes} min • Mastery: {Math.round(topic.mastery_score)}%
                      </p>
                    </div>
                    <div className="flex items-center gap-1.5 rounded-xl bg-slate-900 px-3 py-1.5 text-xs font-bold text-white">
                      {topic.needs_review ? (
                        <>
                          <RotateCcw className="h-3.5 w-3.5" /> Review
                        </>
                      ) : (
                        <>
                          <Play className="h-3.5 w-3.5" /> Start
                        </>
                      )}
                    </div>
                  </button>
                </div>
              );
            })}
          </div>
        </section>
      ))}
    </div>
  );
}
