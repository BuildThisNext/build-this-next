import {
  ProjectFormData,
  DeveloperProfile,
  SkillLevel,
  Goal,
  ProjectType,
  SearchFilters,
} from '../types/api';

/**
 * Maps project purpose string to Goal enum
 */
function mapProjectPurposeToGoal(purpose: string): Goal {
  const purposeMap: Record<string, Goal> = {
    'I want to take part in a competition.': Goal.COMPETITION,
    'I want to learn new skills.': Goal.LEARN_SKILLS,
    'I want to build a portfolio project.': Goal.PORTFOLIO_PROJECT,
    'I want to solve a problem.': Goal.SOLVE_PROBLEM,
  };
  
  return purposeMap[purpose] || Goal.PORTFOLIO_PROJECT;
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
 * Determines skill level based on hours per week and project duration
 * @deprecated Use explicit experience level from form data instead
 */
function determineSkillLevel(hoursPerWeek: number, projectDuration: number): SkillLevel {
  const totalHours = hoursPerWeek * projectDuration;
  
  if (totalHours <= 40) {
    return SkillLevel.AMATEUR;
  } else if (totalHours <= 120) {
    return SkillLevel.NOVICE;
  } else {
    return SkillLevel.ADVANCED;
  }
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
    goals: formData.goals.length > 0 ? formData.goals : [mapProjectPurposeToGoal(formData.projectPurpose)],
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
export function validateFormData(formData: ProjectFormData): { isValid: boolean; errors: string[] } {
  const errors: string[] = [];
  
  if (formData.hoursPerWeek < 1 || formData.hoursPerWeek > 168) {
    errors.push('Hours per week must be between 1 and 168');
  }
  
  if (formData.projectDuration < 1 || formData.projectDuration > 52) {
    errors.push('Project duration must be between 1 and 52 weeks');
  }
  
  if (formData.projectPurpose.trim() === '') {
    errors.push('Project purpose is required');
  }
  
  // Validate experience level
  if (!formData.experienceLevel || !Object.values(SkillLevel).includes(formData.experienceLevel)) {
    errors.push('Please select a valid experience level');
  }
  
  // Check if at least one project type is selected
  const hasProjectType = Object.values(formData.projectTypes).some(Boolean);
  if (!hasProjectType) {
    errors.push('At least one project type must be selected');
  }
  
  // Validate interests (optional but if provided, should be reasonable)
  if (formData.interests.length > 0) {
    const invalidInterests = formData.interests.filter(interest => interest.length > 50);
    if (invalidInterests.length > 0) {
      errors.push('Individual interests should be 50 characters or less');
    }
  }
  
  // Validate industry tags (optional but if provided, should be reasonable)
  if (formData.industryTags.length > 0) {
    const invalidTags = formData.industryTags.filter(tag => tag.length > 30);
    if (invalidTags.length > 0) {
      errors.push('Individual industry tags should be 30 characters or less');
    }
  }
  
  return {
    isValid: errors.length === 0,
    errors,
  };
}
