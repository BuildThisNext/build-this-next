// API Types matching backend schemas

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
  limit: number;
}

export interface ProblemSpacesRequest {
  developer_profile: DeveloperProfile;
  search_filters?: SearchFilters;
  pagination: Pagination;
}

export interface ProblemSpace {
  problem_space_id: string;
  title: string;
  created_at: string;
  problem_identification: Record<string, any>;
  problem_field: Record<string, any>;
  content_safety: Record<string, any>;
  value_identification: Record<string, any>;
  solution_type: Record<string, any>;
  project_duration_estimator: Record<string, any>;
  match_score: number;
  reasoning: string;
}

export interface ProblemSpacesResponse {
  problem_spaces: ProblemSpace[];
  total_count: number;
  page: number;
  limit: number;
}

// Frontend form types
export interface ProjectFormData {
  projectPurpose: string;
  projectDuration: number;
  hoursPerWeek: number;
  projectTypes: {
    web: boolean;
    desktop: boolean;
    mobile: boolean;
    iotRobotics: boolean;
    aiMl: boolean;
    other: boolean;
  };
  interests: string[];
  industryTags: string[];
  goals: Goal[];
}
