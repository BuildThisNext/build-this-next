import React from "react";
import "../styles/UserSubmissionForm.css";
import { useUserSubmission } from "../hooks/useUserSubmission";
import ErrorDisplay from "./ErrorDisplay";
import LoadingSpinner from "./LoadingSpinner";
import TagInput from "./TagInput";

const UserSubmissionForm: React.FC = () => {
  const {
    formData,
    updateFormData,
    submissionState,
    submitForm,
    clearError,
    setError,
    resetForm,
  } = useUserSubmission();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    // Client-side validation
    if (formData.title.length < 10) {
      setError('Title must be at least 10 characters long');
      return;
    }
    
    if (formData.description.length < 50) {
      setError('Description must be at least 50 characters long');
      return;
    }
    
    if (formData.functional_requirements.length === 0) {
      setError('Please provide at least one functional requirement');
      return;
    }
    
    if (formData.target_users.length === 0) {
      setError('Please provide at least one target user group');
      return;
    }
    
    if (formData.pain_points.length === 0) {
      setError('Please provide at least one pain point');
      return;
    }
    
    await submitForm();
  };

  const handleReset = () => {
    resetForm();
  };

  if (submissionState.isLoading) {
    return (
      <div className="form-container">
        <LoadingSpinner 
          size="large" 
          message="Processing your submission..." 
        />
        <div className="text-center mt-lg">
          <p className="text-secondary">
            This process typically takes up to 60 seconds as our AI analyzes your submission.
            Please don't close this page.
          </p>
        </div>
      </div>
    );
  }

  if (submissionState.success && submissionState.response) {
    return (
      <div className="form-container">
        <div className="text-center">
          <div className="text-success mb-lg">
            <div className="text-4xl mb-md">✓</div>
            <h3 className="text-2xl font-semibold text-primary mb-lg">Submission Successful!</h3>
            <p className="text-secondary">{submissionState.response.message}</p>
          </div>
          <div className="mt-xl">
            <button 
              className="btn btn-secondary"
              onClick={handleReset}
            >
              Submit Another Idea
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="form-container">
      <form onSubmit={handleSubmit}>
        {/* Error Display */}
        <ErrorDisplay 
          error={submissionState.error} 
          onDismiss={clearError}
          className="mb-lg"
        />

        {/* Title */}
        <div className="form-group">
          <label htmlFor="title" className="form-label">
            Problem Title <span className="text-error">*</span>
          </label>
          <input
            type="text"
            id="title"
            className="form-input"
            value={formData.title}
            onChange={(e) => updateFormData({ title: e.target.value })}
            placeholder="e.g., Streamlined Task Management for Remote Teams"
            required
          />
          <p className="text-sm text-secondary mt-xs">
            A clear, concise title that describes the problem (min. 10 characters)
          </p>
        </div>

        {/* Description */}
        <div className="form-group">
          <label htmlFor="description" className="form-label">
            Problem Description <span className="text-error">*</span>
          </label>
          <textarea
            id="description"
            className="form-input"
            value={formData.description}
            onChange={(e) => updateFormData({ description: e.target.value })}
            placeholder="Describe the problem in detail, including context and why it matters..."
            rows={4}
            required
          />
          <p className="text-sm text-secondary mt-xs">
            Detailed description of the problem and its impact (min. 50 characters)
          </p>
        </div>

        {/* Functional Requirements */}
        <div className="form-group">
          <label className="form-label">
            Functional Requirements <span className="text-error">*</span>
          </label>
          <TagInput
            value={formData.functional_requirements}
            onChange={(tags) => updateFormData({ functional_requirements: tags })}
            placeholder="Add a requirement and press Enter"
            maxTags={10}
          />
          <p className="text-sm text-secondary mt-xs">
            Key features or capabilities the solution should have (min. 1 required)
          </p>
        </div>

        {/* Target Users */}
        <div className="form-group">
          <label className="form-label">
            Target Users <span className="text-error">*</span>
          </label>
          <TagInput
            value={formData.target_users}
            onChange={(tags) => updateFormData({ target_users: tags })}
            placeholder="Add a user group and press Enter"
            maxTags={8}
          />
          <p className="text-sm text-secondary mt-xs">
            Who would benefit from this solution? (min. 1 required)
          </p>
        </div>

        {/* Pain Points */}
        <div className="form-group">
          <label className="form-label">
            Pain Points <span className="text-error">*</span>
          </label>
          <TagInput
            value={formData.pain_points}
            onChange={(tags) => updateFormData({ pain_points: tags })}
            placeholder="Add a pain point and press Enter"
            maxTags={8}
          />
          <p className="text-sm text-secondary mt-xs">
            Specific problems or frustrations users currently face (min. 1 required)
          </p>
        </div>

        {/* Submit Button */}
        <div className="text-center mt-xl">
          <button
            type="submit"
            className="btn btn-primary"
            disabled={submissionState.isLoading}
          >
            {submissionState.isLoading ? "Submitting..." : "Submit Problem Space"}
          </button>
        </div>
      </form>
    </div>
  );
};

export default UserSubmissionForm;
