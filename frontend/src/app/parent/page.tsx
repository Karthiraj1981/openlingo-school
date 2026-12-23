"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/lib/api";
import type { VideoResource } from "@/types";

const PARENT_ID = "user-parent-1";
const STUDENT_ID = "user-student-1";

export default function ParentPage() {
  const qc = useQueryClient();
  const [syllabusTitle, setSyllabusTitle] = useState("Chapter 3: Linear Equations");
  const [gradeLevel, setGradeLevel] = useState("Grade 7");
  const [syllabusText, setSyllabusText] = useState(
    "Chapter 3: Linear Equations\n- One-Step Equations\n- Two-Step Equations with Variables"
  );
  const [dailyBudget, setDailyBudget] = useState(20);
  const [swapUrls, setSwapUrls] = useState<Record<string, string>>({});
  const [swapStarts, setSwapStarts] = useState<Record<string, number>>({});

  const dashQuery = useQuery({
    queryKey: ["parent-dash", STUDENT_ID],
    queryFn: () =>
      apiFetch<{
        student_name: string;
        total_xp: number;
        weekly_xp: number;
        current_streak_days: number;
        avg_mastery_pct: number;
        weak_topics: { topic_id: string; title: string; mastery_score: number; needs_review: boolean }[];
        pending_videos: VideoResource[];
        weekly_plan: { daily_minutes_budget: number; buffer_days: string[]; schedule_blocks: any[] } | null;
      }>(`/parent/dashboard/${STUDENT_ID}`, { userId: PARENT_ID }),
  });

  const parseMutation = useMutation({
    mutationFn: () =>
      apiFetch("/parent/textbooks/parse", {
        method: "POST",
        userId: PARENT_ID,
        body: JSON.stringify({
          subject_id: "subj-math",
          title: syllabusTitle,
          grade_level: gradeLevel,
          syllabus_text: syllabusText,
        }),
      }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["parent-dash", STUDENT_ID] }),
  });

  const curateMutation = useMutation({
    mutationFn: ({
      videoId,
      action,
      youtubeUrl,
      startSec,
    }: {
      videoId: string;
      action: "approve" | "swap" | "flag_broken";
      youtubeUrl?: string;
      startSec?: number;
    }) =>
      apiFetch(`/parent/videos/${videoId}/curate`, {
        method: "POST",
        userId: PARENT_ID,
        body: JSON.stringify({
          action,
          youtube_url: youtubeUrl,
          start_sec: startSec || 0,
        }),
      }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["parent-dash", STUDENT_ID] }),
  });

  const planMutation = useMutation({
    mutationFn: (minutes: number) =>
      apiFetch(`/parent/weekly-plans/${STUDENT_ID}`, {
        method: "PUT",
        userId: PARENT_ID,
        body: JSON.stringify({
          daily_minutes_budget: minutes,
          buffer_days: ["Sunday"],
          regenerate: true,
        }),
      }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["parent-dash", STUDENT_ID] }),
  });

  const dash = dashQuery.data;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h1 className="text-2xl font-extrabold text-slate-900">Parent Portal</h1>
          <p className="text-sm text-slate-600">
            Supportive progress insights, syllabus parsing, video approvals/swaps, and weekly pacing.
          </p>
        </div>
      </div>

      {dash && (
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
          <div className="rounded-2xl border border-slate-200 bg-white p-4">
            <p className="text-xs font-bold text-slate-500">AVERAGE MASTERY</p>
            <p className="mt-1 text-2xl font-extrabold text-slate-900">{dash.avg_mastery_pct}%</p>
          </div>
          <div className="rounded-2xl border border-slate-200 bg-white p-4">
            <p className="text-xs font-bold text-slate-500">WEEKLY XP</p>
            <p className="mt-1 text-2xl font-extrabold text-slate-900">{dash.weekly_xp}</p>
          </div>
          <div className="rounded-2xl border border-slate-200 bg-white p-4">
            <p className="text-xs font-bold text-slate-500">HABIT STREAK</p>
            <p className="mt-1 text-2xl font-extrabold text-slate-900">{dash.current_streak_days} days</p>
          </div>
          <div className="rounded-2xl border border-slate-200 bg-white p-4">
            <p className="text-xs font-bold text-slate-500">TOPICS FOR GENTLE REVIEW</p>
            <p className="mt-1 text-2xl font-extrabold text-slate-900">{dash.weak_topics.length}</p>
          </div>
        </div>
      )}

      <div className="grid gap-6 lg:grid-cols-2">
        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <h2 className="text-lg font-extrabold text-slate-900">1. Syllabus & Textbook Generator</h2>
          <p className="mt-1 text-xs text-slate-600">
            Paste textbook chapters/topics or upload a syllabus to generate structured lessons and practice checks.
          </p>
          <div className="mt-3 space-y-3">
            <div className="grid gap-3 sm:grid-cols-2">
              <input
                type="text"
                value={syllabusTitle}
                onChange={(e) => setSyllabusTitle(e.target.value)}
                placeholder="Syllabus / Textbook title"
                className="rounded-xl border border-slate-300 px-3 py-2 text-sm"
              />
              <input
                type="text"
                value={gradeLevel}
                onChange={(e) => setGradeLevel(e.target.value)}
                placeholder="Grade level"
                className="rounded-xl border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <textarea
              rows={4}
              value={syllabusText}
              onChange={(e) => setSyllabusText(e.target.value)}
              className="w-full rounded-xl border border-slate-300 p-3 text-sm"
            />
            <button
              type="button"
              onClick={() => parseMutation.mutate()}
              className="rounded-xl bg-slate-900 px-4 py-2 text-sm font-bold text-white hover:bg-slate-800"
            >
              {parseMutation.isPending ? "Generating..." : "Generate Curriculum & Videos"}
            </button>
          </div>
        </section>

        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <h2 className="text-lg font-extrabold text-slate-900">2. Weekly Study Plan & Daily Minutes</h2>
          <p className="mt-1 text-xs text-slate-600">
            Tune daily study time and keep buffer/review days open so learning stays steady.
          </p>
          <div className="mt-3 flex items-center gap-3">
            <label className="text-sm font-semibold text-slate-700">Daily Minutes:</label>
            <input
              type="number"
              min={5}
              max={120}
              value={dailyBudget}
              onChange={(e) => setDailyBudget(Number(e.target.value))}
              className="w-24 rounded-xl border border-slate-300 px-3 py-1.5 text-sm"
            />
            <button
              type="button"
              onClick={() => planMutation.mutate(dailyBudget)}
              className="rounded-xl bg-brand-green px-4 py-2 text-sm font-bold text-white hover:bg-brand-greenDark"
            >
              Update Weekly Plan
            </button>
          </div>

          <div className="mt-4 space-y-2">
            {(dash?.weekly_plan?.schedule_blocks || []).map((b: any) => (
              <div key={b.day} className="rounded-xl bg-slate-50 px-3 py-2 text-xs">
                <span className="font-extrabold text-slate-900">{b.day}:</span>{" "}
                <span className="text-slate-700">{b.title}</span>
              </div>
            ))}
          </div>
        </section>
      </div>

      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <h2 className="text-lg font-extrabold text-slate-900">3. Video Curation, Approval & Swap</h2>
        <p className="mt-1 text-xs text-slate-600">
          Approve suggested videos (such as Mathantics), swap to a replacement YouTube URL + timestamp, or flag broken links.
        </p>

        <div className="mt-4 space-y-3">
          {(dash?.pending_videos || []).map((vid) => (
            <div key={vid.id} className="rounded-xl border border-slate-200 p-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <p className="text-sm font-extrabold text-slate-900">{vid.title}</p>
                  <p className="text-xs text-slate-600">
                    Channel: {vid.channel_name} • Status:{" "}
                    <span className="font-bold uppercase">{vid.status}</span>
                  </p>
                </div>
                <div className="flex flex-wrap gap-2">
                  <button
                    type="button"
                    onClick={() => curateMutation.mutate({ videoId: vid.id, action: "approve" })}
                    className="rounded-lg bg-emerald-600 px-3 py-1.5 text-xs font-bold text-white"
                  >
                    Approve
                  </button>
                  <button
                    type="button"
                    onClick={() => curateMutation.mutate({ videoId: vid.id, action: "flag_broken" })}
                    className="rounded-lg bg-amber-100 px-3 py-1.5 text-xs font-bold text-amber-900"
                  >
                    Flag Unavailable
                  </button>
                </div>
              </div>

              <div className="mt-3 flex flex-wrap items-center gap-2">
                <input
                  type="text"
                  placeholder="Replacement YouTube URL or ID..."
                  value={swapUrls[vid.id] || ""}
                  onChange={(e) => setSwapUrls((prev) => ({ ...prev, [vid.id]: e.target.value }))}
                  className="min-w-[220px] flex-1 rounded-lg border border-slate-300 px-3 py-1.5 text-xs"
                />
                <input
                  type="number"
                  min={0}
                  placeholder="Start sec"
                  value={swapStarts[vid.id] ?? 0}
                  onChange={(e) => setSwapStarts((prev) => ({ ...prev, [vid.id]: Number(e.target.value) }))}
                  className="w-24 rounded-lg border border-slate-300 px-2.5 py-1.5 text-xs"
                />
                <button
                  type="button"
                  onClick={() =>
                    curateMutation.mutate({
                      videoId: vid.id,
                      action: "swap",
                      youtubeUrl: swapUrls[vid.id],
                      startSec: swapStarts[vid.id] || 0,
                    })
                  }
                  className="rounded-lg bg-slate-900 px-3 py-1.5 text-xs font-bold text-white"
                >
                  Swap Video
                </button>
              </div>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
