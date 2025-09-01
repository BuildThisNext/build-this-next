import { useState } from 'react';
import { UserProblemSpaceSubmission, UserSubmissionResponse } from '../types/api';
import { apiService } from '../services/api';

interface SubmissionState {
  isLoading: boolean;
  error: string | null;
  success: boolean;
  response: UserSubmissionResponse | null;
}

export const useUserSubmission = () => {
  const [formData, setFormData] = useState<UserProblemSpaceSubmission>({
    title: '',
    description: '',
    functional_requirements: [],
    target_users: [],
    pain_points: [],
  });

  const [submissionState, setSubmissionState] = useState<SubmissionState>({
    isLoading: false,
    error: null,
    success: false,
    response: null,
  });

  const updateFormData = (updates: Partial<UserProblemSpaceSubmission>) => {
    setFormData(prev => ({ ...prev, ...updates }));
  };

  const clearError = () => {
    setSubmissionState(prev => ({ ...prev, error: null }));
  };

  const setError = (error: string) => {
    setSubmissionState(prev => ({ ...prev, error }));
  };

  const resetForm = () => {
    setFormData({
      title: '',
      description: '',
      functional_requirements: [],
      target_users: [],
      pain_points: [],
    });
    setSubmissionState({
      isLoading: false,
      error: null,
      success: false,
      response: null,
    });
  };

  const submitForm = async (): Promise<UserSubmissionResponse | null> => {
    setSubmissionState(prev => ({
      ...prev,
      isLoading: true,
      error: null,
      success: false,
      response: null,
    }));

    const maxRetries = 2;
    let retryCount = 0;

    while (retryCount <= maxRetries) {
      try {
        const response = await apiService.submitUserProblemSpace(formData);
        setSubmissionState(prev => ({
          ...prev,
          isLoading: false,
          success: true,
          response,
        }));
        return response;
      } catch (error) {
        retryCount++;
        
        // If it's a timeout error and we haven't exceeded retries, try again
        if (error instanceof Error && 
            (error.message.includes('timeout') || error.message.includes('ECONNABORTED')) && 
            retryCount <= maxRetries) {
          
          console.log(`Attempt ${retryCount} failed due to timeout, retrying...`);
          // Wait a bit before retrying
          await new Promise(resolve => setTimeout(resolve, 2000));
          continue;
        }
        
        // If it's not a timeout or we've exhausted retries, show the error
        const errorMessage = error instanceof Error ? error.message : 'Submission failed';
        setSubmissionState(prev => ({
          ...prev,
          isLoading: false,
          error: errorMessage,
          success: false,
        }));
        return null;
      }
    }
    
    return null;
  };

  return {
    formData,
    updateFormData,
    submissionState,
    submitForm,
    clearError,
    setError,
    resetForm,
  };
};
