import { useState, useCallback } from 'react';
import { ProjectFormData, ProblemSpacesResponse, SkillLevel } from '../types/api';
import { apiService, ApiError } from '../services/api';
import { transformFormDataToDeveloperProfile, transformFormDataToSearchFilters, validateFormData } from '../utils/formTransformers';

interface UseProjectFormReturn {
  // Form state
  formData: ProjectFormData;
  updateFormData: (updates: Partial<ProjectFormData>) => void;
  
  // API state
  isLoading: boolean;
  error: string | null;
  result: ProblemSpacesResponse | null;
  
  // Actions
  submitForm: () => Promise<void>;
  resetForm: () => void;
  clearError: () => void;
}

const initialFormData: ProjectFormData = {
  projectPurpose: "I want to take part in a competition.",
  projectDuration: 4,
  hoursPerWeek: 10,
  experienceLevel: SkillLevel.NOVICE,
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

  const submitForm = useCallback(async () => {
    try {
      setIsLoading(true);
      setError(null);
      setResult(null);

      // Validate form data
      const validation = validateFormData(formData);
      if (!validation.isValid) {
        setError(validation.errors.join(', '));
        return;
      }

      // Transform form data to API format
      const developerProfile = transformFormDataToDeveloperProfile(formData);
      const searchFilters = transformFormDataToSearchFilters(formData);

      // Make API call
      const response = await apiService.getProblemSpaces(developerProfile, searchFilters);
      setResult(response);
    } catch (err) {
      if (err instanceof ApiError) {
        setError(err.message);
      } else {
        setError('An unexpected error occurred. Please try again.');
      }
      console.error('Form submission error:', err);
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
    isLoading,
    error,
    result,
    submitForm,
    resetForm,
    clearError,
  };
}
