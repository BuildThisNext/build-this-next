export enum SkillLevel {
  AMATEUR = "amateur",
  NOVICE = "novice",
  ADVANCED = "advanced",
}

export enum Goal {
  PORTFOLIO_PROJECT = "portfolio_project",
  LEARN_SKILLS = "learn_skills",
  COMPETITION = "competition",
  SOLVE_PROBLEM = "solve_problem",
  SIDE_HUSTLE = "side_hustle",
}

export enum ProjectType {
  WEB_APP = "web_app",
  MOBILE_APP = "mobile_app",
  DESKTOP_APP = "desktop_app",
  IOT_PROJECT = "iot_project",
  ROBOTICS_PROJECT = "robotics_project",
  API_SERVICE = "api_service",
  AI_MODEL = "ai_model",
  HARDWARE_DEVICE = "hardware_device",
  OTHER = "other",
}

export interface SourceArticle {
  title: string;
  url: string;
  body: string;
  source: string;
  pulled_at: string;
}

export interface ProblemIdentification {
  description: string;
  pain_points: string[];
  functional_requirements: string[];
  source_article: SourceArticle;
}

export interface ProblemField {
  primary_field: string;
  secondary_fields: string[];
  industry_tags: string[];
  target_users: string[];
  embeddings?: number[];
}

export interface ContentSafety {
  safety_score: number;
  safety_approved: boolean;
  safety_reasoning?: string;
}

export interface ValueIdentification {
  value_score: number;
  originality_score: number;
  social_impact_score: number;
  market_potential_score: number;
  business_viability_score: number;
  value_reasoning?: string;
  originality_reasoning?: string;
  social_impact_reasoning?: string;
  market_potential_reasoning?: string;
  business_viability_reasoning?: string;
}

export interface SolutionType {
  potential_solution_types: string[];
  confidence_score: number;
}

export interface DeveloperHours {
  amateur_developer_0_2yrs?: number;
  novice_developer_2_5yrs?: number;
  'advanced_developer_5+yrs'?: number;
}

export interface ProjectDurationEstimator {
  complexity_score: number;
  developer_hours: DeveloperHours;
  complexity_factors: string[];
  risk_factors: string[];
  confidence_score: number;
}

export interface DeveloperProfile {
  skill_level: SkillLevel;
  available_hours_per_week: number;
  project_duration_weeks: number;
  project_types: ProjectType[];
  goals: Goal[];
  interests: string[];
}

export interface SearchFilters {
  industry_tags?: string[];
}

export interface Pagination {
  page: number;
  limit: number;
}

export interface ProblemSpace {
  problem_space_id: string;
  title?: string;
  created_at: string;
  problem_identification: ProblemIdentification;
  problem_field: ProblemField;
  content_safety: ContentSafety;
  value_identification: ValueIdentification;
  solution_type: SolutionType;
  project_duration_estimator: ProjectDurationEstimator;
  match_score: number;
  reasoning: string;
}

export interface ProblemSpacesRequest {
  developer_profile: DeveloperProfile;
  search_filters?: SearchFilters;
  pagination: Pagination;
}

export interface ProblemSpacesResponse {
  problem_spaces: ProblemSpace[];
  total_count: number;
  page: number;
  limit: number;
  relaxed?: boolean;
}

export interface ClaimProblemSpaceResponse {
  problem_space_id: string;
  title?: string;
  claimed_at: string;
  message: string;
}

export interface UserSubmissionValidationResponse {
  is_valid: boolean;
  safety_approved: boolean;
  safety_score: number;
  message: string;
}

export interface UserProblemSpaceSubmission {
  title: string;
  description: string;
  functional_requirements: string[];
  target_users: string[];
  pain_points: string[];
}

export interface UserSubmissionResponse {
  success: boolean;
  problem_space_id: string;
  message: string;
}

export interface FeedbackRequest {
  name: string;
  email: string;
  feedback_type: string;
  message: string;
}

export interface FeedbackResponse {
  id: string;
  name: string;
  email: string;
  feedback_type: string;
  message: string;
  created_at: string;
  status_message: string;
}
