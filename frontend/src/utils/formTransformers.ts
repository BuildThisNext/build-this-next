import {
  DeveloperProfile,
  SkillLevel,
  Goal,
  ProjectType,
  SearchFilters,
} from '../types/api';
import { ProjectFormData, FormValidationResult } from '../types/forms';
import { FORM_VALIDATION_RULES } from '../types/constants';

/**
 * Maps project goal string to Goal enum
 */
function mapProjectGoalToGoal(goal: string): Goal {
  const goalMap: Record<string, Goal> = {
    'I want to take part in a competition.': Goal.COMPETITION,
    'I want to learn new skills.': Goal.LEARN_SKILLS,
    'I want to build a portfolio project.': Goal.PORTFOLIO_PROJECT,
    'I want to solve a problem.': Goal.SOLVE_PROBLEM,
  };
  
  return goalMap[goal] || Goal.PORTFOLIO_PROJECT;
}

/**
 * Maps frontend project types to backend ProjectType enums
 */
function mapProjectTypesToBackend(projectTypes: ProjectFormData['projectTypes']): ProjectType[] {
  const mappedTypes: ProjectType[] = [];
  
  if (projectTypes.web) {
    mappedTypes.push(ProjectType.WEB_APP);
  }
  
  if (projectTypes.desktop) {
    mappedTypes.push(ProjectType.DESKTOP_APP);
  }
  
  if (projectTypes.mobile) {
    mappedTypes.push(ProjectType.MOBILE_APP);
  }
  
  if (projectTypes.iotRobotics) {
    mappedTypes.push(ProjectType.IOT_PROJECT, ProjectType.ROBOTICS_PROJECT);
  }
  
  if (projectTypes.aiMl) {
    mappedTypes.push(ProjectType.AI_MODEL);
  }
  
  if (projectTypes.other) {
    mappedTypes.push(ProjectType.OTHER);
  }
  
  // Ensure at least one project type is selected
  if (mappedTypes.length === 0) {
    mappedTypes.push(ProjectType.WEB_APP);
  }
  
  return mappedTypes;
}



/**
 * Transforms form data to DeveloperProfile for API request
 */
export function transformFormDataToDeveloperProfile(formData: ProjectFormData): DeveloperProfile {
  return {
    skill_level: formData.experienceLevel,
    available_hours_per_week: formData.hoursPerWeek,
    project_duration_weeks: formData.projectDuration,
    project_types: mapProjectTypesToBackend(formData.projectTypes),
    goals: formData.goals.length > 0 ? formData.goals : [mapProjectGoalToGoal(formData.projectGoal)],
    interests: formData.interests,
  };
}

/**
 * Transforms form data to SearchFilters for API request
 */
export function transformFormDataToSearchFilters(formData: ProjectFormData): SearchFilters | undefined {
  if (formData.industryTags.length === 0) {
    return undefined;
  }
  
  return {
    industry_tags: formData.industryTags,
  };
}

/**
 * Validates form data before submission
 */
export function validateFormData(formData: ProjectFormData): FormValidationResult {
  const errors: string[] = [];
  
  if (formData.hoursPerWeek < FORM_VALIDATION_RULES.HOURS_PER_WEEK.min || 
      formData.hoursPerWeek > FORM_VALIDATION_RULES.HOURS_PER_WEEK.max) {
    errors.push(`Hours per week must be between ${FORM_VALIDATION_RULES.HOURS_PER_WEEK.min} and ${FORM_VALIDATION_RULES.HOURS_PER_WEEK.max}`);
  }
  
  if (formData.projectDuration < FORM_VALIDATION_RULES.PROJECT_DURATION.min || 
      formData.projectDuration > FORM_VALIDATION_RULES.PROJECT_DURATION.max) {
    errors.push(`Project duration must be between ${FORM_VALIDATION_RULES.PROJECT_DURATION.min} and ${FORM_VALIDATION_RULES.PROJECT_DURATION.max} weeks`);
  }
  
  if (formData.projectGoal.trim() === '') {
    errors.push('Project goal is required');
  }
  
  if (!formData.experienceLevel || !Object.values(SkillLevel).includes(formData.experienceLevel)) {
    errors.push('Please select a valid experience level');
  }
  
  const hasProjectType = Object.values(formData.projectTypes).some(Boolean);
  if (!hasProjectType) {
    errors.push('At least one project type must be selected');
  }
  
  if (formData.interests.length > 0) {
    const invalidInterests = formData.interests.filter(interest => 
      interest.length > FORM_VALIDATION_RULES.INTEREST_MAX_LENGTH
    );
    if (invalidInterests.length > 0) {
      errors.push(`Individual interests should be ${FORM_VALIDATION_RULES.INTEREST_MAX_LENGTH} characters or less`);
    }
  }
  
  if (formData.industryTags.length > 0) {
    const invalidTags = formData.industryTags.filter(tag => 
      tag.length > FORM_VALIDATION_RULES.INDUSTRY_TAG_MAX_LENGTH
    );
    if (invalidTags.length > 0) {
      errors.push(`Individual industry tags should be ${FORM_VALIDATION_RULES.INDUSTRY_TAG_MAX_LENGTH} characters or less`);
    }
  }
  
  return {
    isValid: errors.length === 0,
    errors,
  };
}
