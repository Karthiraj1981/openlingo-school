export interface VideoResource {
  id: string;
  topic_id: string;
  title: string;
  channel_name: string;
  youtube_url: string;
  video_id: string;
  start_sec: number;
  end_sec: number | null;
  status: "pending_review" | "approved" | "swapped" | "broken" | string;
  is_approved: boolean;
  swapped_from_id: string | null;
  notes: string | null;
}

export interface PracticeQuestion {
  id: string;
  type: string;
  prompt: string;
  options: string[];
  answer: string;
  hint?: string;
}

export interface Topic {
  id: string;
  chapter_id: string;
  title: string;
  order_index: number;
  estimated_minutes: number;
  explanation: string;
  learning_objectives: string[];
  practice_questions: PracticeQuestion[];
  is_visible: boolean;
  is_locked: boolean;
  videos: VideoResource[];
  mastery_score: number;
  needs_review: boolean;
}

export interface Chapter {
  id: string;
  textbook_id: string;
  title: string;
  order_index: number;
  is_visible: boolean;
  is_locked: boolean;
  topics: Topic[];
}

export interface GamificationProfile {
  id: string;
  student_id: string;
  total_xp: number;
  weekly_xp: number;
  gems: number;
  current_streak_days: number;
  streak_freezes_available: number;
  league_tier: string;
  opt_in_league: boolean;
  comparison_mode: string;
  badges: { id: string; title: string; description: string }[];
}

export interface Reward {
  id: string;
  student_id: string;
  title: string;
  description: string | null;
  gem_cost: number;
  is_redeemed: boolean;
}
