import { SkillLevel, Goal } from './api';

export interface ProjectFormData {
  projectGoal: string;
  projectDuration: number;
  hoursPerWeek: number;
  experienceLevel: SkillLevel;
  projectTypes: ProjectTypePreferences;
  interests: string[];
  industryTags: string[];
  goals: Goal[];
}

export interface ProjectTypePreferences {
  web: boolean;
  desktop: boolean;
  mobile: boolean;
  iotRobotics: boolean;
  aiMl: boolean;
  other: boolean;
}

export interface FormValidationResult {
  isValid: boolean;
  errors: string[];
}

export interface FormSubmissionState {
  isLoading: boolean;
  error: string | null;
  success: boolean;
}
