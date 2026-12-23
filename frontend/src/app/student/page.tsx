"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "@/lib/api";
import type { Chapter, GamificationProfile, Reward, Topic } from "@/types";
import { LearningPath } from "@/components/LearningPath";
import { LessonModal } from "@/components/LessonModal";
import { Flame, Gem, Trophy, Shield } from "lucide-react";

const STUDENT_ID = "user-student-1";

export default function StudentPage() {
  const qc = useQueryClient();
  const [selected, setSelected] = useState<{ topic: Topic; mode: "lesson" | "review" } | null>(null);

  const pathQuery = useQuery({
    queryKey: ["student-path", STUDENT_ID],
    queryFn: () => apiFetch<Chapter[]>(`/student/path/${STUDENT_ID}`, { userId: STUDENT_ID }),
  });

  const gpQuery = useQuery({
    queryKey: ["gamification", STUDENT_ID],
    queryFn: () => apiFetch<GamificationProfile>(`/student/gamification/${STUDENT_ID}`, { userId: STUDENT_ID }),
  });

  const leagueQuery = useQuery({
    queryKey: ["league", STUDENT_ID],
    queryFn: () =>
      apiFetch<{ opted_in: boolean; comparison_mode: string; message?: string; entries: any[] }>(
        `/student/leagues/${STUDENT_ID}`,
        { userId: STUDENT_ID }
      ),
  });

  const rewardsQuery = useQuery({
    queryKey: ["rewards", STUDENT_ID],
    queryFn: () => apiFetch<Reward[]>(`/student/rewards/${STUDENT_ID}`, { userId: STUDENT_ID }),
  });

  const completeMutation = useMutation({
    mutationFn: ({ topicId, mode, answers }: { topicId: string; mode: "lesson" | "review"; answers: Record<string, string> }) =>
      apiFetch("/student/sessions/complete", {
        method: "POST",
        userId: STUDENT_ID,
        body: JSON.stringify({
          student_id: STUDENT_ID,
          topic_id: topicId,
          session_type: mode,
          duration_minutes: 10,
          answers,
        }),
      }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["student-path", STUDENT_ID] });
      qc.invalidateQueries({ queryKey: ["gamification", STUDENT_ID] });
      qc.invalidateQueries({ queryKey: ["league", STUDENT_ID] });
    },
  });

  const freezeMutation = useMutation({
    mutationFn: () =>
      apiFetch<GamificationProfile>(`/student/gamification/${STUDENT_ID}/streak-freeze`, {
        method: "POST",
        userId: STUDENT_ID,
      }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["gamification", STUDENT_ID] }),
  });

  const toggleLeagueMutation = useMutation({
    mutationFn: (optIn: boolean) =>
      apiFetch(`/student/gamification/${STUDENT_ID}/preferences`, {
        method: "PATCH",
        userId: STUDENT_ID,
        body: JSON.stringify({ opt_in_league: optIn, comparison_mode: "mastery_and_xp" }),
      }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["gamification", STUDENT_ID] });
      qc.invalidateQueries({ queryKey: ["league", STUDENT_ID] });
    },
  });

  const redeemMutation = useMutation({
    mutationFn: (rewardId: string) =>
      apiFetch(`/student/rewards/${rewardId}/redeem?student_id=${STUDENT_ID}`, {
        method: "POST",
        userId: STUDENT_ID,
      }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["rewards", STUDENT_ID] });
      qc.invalidateQueries({ queryKey: ["gamification", STUDENT_ID] });
    },
  });

  const gp = gpQuery.data;

  return (
    <div className="space-y-6">
      {gp && (
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
          <div className="rounded-2xl border border-slate-200 bg-white p-4">
            <div className="flex items-center gap-2 text-xs font-bold text-amber-600">
              <Flame className="h-4 w-4" /> DAILY STREAK
            </div>
            <p className="mt-1 text-2xl font-extrabold text-slate-900">{gp.current_streak_days} days</p>
            <button
              type="button"
              onClick={() => freezeMutation.mutate()}
              className="mt-2 inline-flex items-center gap-1 rounded-lg bg-slate-100 px-2 py-1 text-xs font-bold text-slate-700 hover:bg-slate-200"
            >
              <Shield className="h-3 w-3" /> Streak Savers ({gp.streak_freezes_available})
            </button>
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-4">
            <div className="text-xs font-bold text-emerald-600">WEEKLY / TOTAL XP</div>
            <p className="mt-1 text-2xl font-extrabold text-slate-900">
              {gp.weekly_xp} <span className="text-sm font-semibold text-slate-500">/ {gp.total_xp} XP</span>
            </p>
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-4">
            <div className="flex items-center gap-2 text-xs font-bold text-sky-600">
              <Gem className="h-4 w-4" /> GEMS
            </div>
            <p className="mt-1 text-2xl font-extrabold text-slate-900">{gp.gems}</p>
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-4">
            <div className="flex items-center gap-2 text-xs font-bold text-purple-600">
              <Trophy className="h-4 w-4" /> LEAGUE
            </div>
            <p className="mt-1 text-sm font-extrabold text-slate-900">{gp.league_tier}</p>
            <label className="mt-2 flex items-center gap-1.5 text-xs text-slate-600">
              <input
                type="checkbox"
                checked={gp.opt_in_league}
                onChange={(e) => toggleLeagueMutation.mutate(e.target.checked)}
              />
              Opt-in friendly view
            </label>
          </div>
        </div>
      )}

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="lg:col-span-2">
          {pathQuery.isLoading ? (
            <p className="text-sm text-slate-600">Loading skill path...</p>
          ) : (
            <LearningPath
              chapters={pathQuery.data || []}
              onSelectTopic={(topic, mode) => setSelected({ topic, mode })}
            />
          )}
        </div>

        <aside className="space-y-6">
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
            <h3 className="text-base font-extrabold text-slate-900">Friendly Growth League</h3>
            {leagueQuery.data && !leagueQuery.data.opted_in ? (
              <p className="mt-2 text-xs text-slate-600">{leagueQuery.data.message}</p>
            ) : (
              <ul className="mt-3 space-y-2">
                {(leagueQuery.data?.entries || []).map((entry, i) => (
                  <li key={entry.name} className="flex items-center justify-between rounded-xl bg-slate-50 px-3 py-2 text-xs">
                    <span className="font-bold text-slate-800">
                      #{i + 1} {entry.name}
                    </span>
                    <span className="font-semibold text-slate-600">
                      {entry.weekly_xp} XP • {entry.mastery_avg}% mastery
                    </span>
                  </li>
                ))}
              </ul>
            )}
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
            <h3 className="text-base font-extrabold text-slate-900">Parent Rewards</h3>
            <div className="mt-3 space-y-2.5">
              {(rewardsQuery.data || []).map((r) => (
                <div key={r.id} className="rounded-xl border border-slate-200 p-3">
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-bold text-slate-900">{r.title}</span>
                    <span className="rounded-full bg-sky-100 px-2 py-0.5 text-xs font-bold text-sky-800">
                      {r.gem_cost} gems
                    </span>
                  </div>
                  {r.description && <p className="mt-1 text-xs text-slate-600">{r.description}</p>}
                  <button
                    type="button"
                    disabled={r.is_redeemed || (gp ? gp.gems < r.gem_cost : true)}
                    onClick={() => redeemMutation.mutate(r.id)}
                    className="mt-2 rounded-lg bg-slate-900 px-3 py-1 text-xs font-bold text-white disabled:opacity-40"
                  >
                    {r.is_redeemed ? "Redeemed" : "Redeem Reward"}
                  </button>
                </div>
              ))}
            </div>
          </div>
        </aside>
      </div>

      {selected && (
        <LessonModal
          topic={selected.topic}
          mode={selected.mode}
          onClose={() => setSelected(null)}
          onComplete={async (answers) => {
            await completeMutation.mutateAsync({
              topicId: selected.topic.id,
              mode: selected.mode,
              answers,
            });
          }}
        />
      )}
    </div>
  );
}
