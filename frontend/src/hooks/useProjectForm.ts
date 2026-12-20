import { useState, useCallback } from 'react';
import { ProblemSpacesResponse } from '../types/api';
import { ProjectFormData, FormSubmissionState } from '../types/forms';
import { DEFAULT_FORM_VALUES } from '../types/constants';
import { apiService, ApiError } from '../services/api';
import { transformFormDataToDeveloperProfile, transformFormDataToSearchFilters, validateFormData } from '../utils/formTransformers';

interface UseProjectFormReturn {
  formData: ProjectFormData;
  updateFormData: (updates: Partial<ProjectFormData>) => void;
  submissionState: FormSubmissionState;
  result: ProblemSpacesResponse | null;
  submitForm: () => Promise<ProblemSpacesResponse | null>;
  resetForm: () => void;
  clearError: () => void;
}

const initialFormData: ProjectFormData = {
  projectGoal: DEFAULT_FORM_VALUES.PROJECT_GOAL,
  projectDuration: DEFAULT_FORM_VALUES.PROJECT_DURATION,
  hoursPerWeek: DEFAULT_FORM_VALUES.HOURS_PER_WEEK,
  experienceLevel: DEFAULT_FORM_VALUES.EXPERIENCE_LEVEL,
  projectTypes: {
    web: true,
    desktop: false,
    mobile: true,
    iotRobotics: true,
    aiMl: false,
    other: false,
  },
  interests: [],
  industryTags: [],
  goals: [],
};

export function useProjectForm(): UseProjectFormReturn {
  const [formData, setFormData] = useState<ProjectFormData>(initialFormData);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<ProblemSpacesResponse | null>(null);

  const updateFormData = useCallback((updates: Partial<ProjectFormData>) => {
    setFormData(prev => ({ ...prev, ...updates }));
    // Clear error when user makes changes
    if (error) {
      setError(null);
    }
  }, [error]);

  const submitForm = useCallback(async (): Promise<ProblemSpacesResponse | null> => {
    try {
      setIsLoading(true);
      setError(null);
      setResult(null);

      // Validate form data
      const validation = validateFormData(formData);
      if (!validation.isValid) {
        setError(validation.errors.join(', '));
        return null;
      }

      // Transform form data to API format
      const developerProfile = transformFormDataToDeveloperProfile(formData);
      const searchFilters = transformFormDataToSearchFilters(formData);

      // Make API call
      const response = await apiService.getProblemSpaces(developerProfile, searchFilters);
      setResult(response);
      return response;
    } catch (err) {
      if (err instanceof ApiError) {
        setError(err.message);
      } else {
        setError('An unexpected error occurred. Please try again.');
      }
      console.error('Form submission error:', err);
      return null;
    } finally {
      setIsLoading(false);
    }
  }, [formData]);

  const resetForm = useCallback(() => {
    setFormData(initialFormData);
    setError(null);
    setResult(null);
  }, []);

  const clearError = useCallback(() => {
    setError(null);
  }, []);

  return {
    formData,
    updateFormData,
    submissionState: {
      isLoading,
      error,
      success: result !== null,
    },
    result,
    submitForm,
    resetForm,
    clearError,
  };
}
