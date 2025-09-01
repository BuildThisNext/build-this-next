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
        <div className="processing-note">
          <p>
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
        <div className="success-message">
          <div className="success-icon">✓</div>
          <h3>Submission Successful!</h3>
          <p>{submissionState.response.message}</p>
          <div className="form-actions">
            <button 
              className="secondary-button"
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
          className="form-error"
        />

        <div className="form-group">
          <label htmlFor="title">
            Problem Space Title <span className="required">*</span>
          </label>
          <input
            type="text"
            id="title"
            value={formData.title}
            onChange={(e) => updateFormData({ title: e.target.value })}
            className="text-input"
            placeholder="e.g., Sustainable Food Delivery for Urban Areas"
            required
            minLength={10}
            maxLength={3000}
          />
          <small className="form-help">
            Provide a clear, descriptive title (10-3000 characters)
          </small>
        </div>

        <div className="form-group">
          <label htmlFor="description">
            Detailed Problem Description <span className="required">*</span>
          </label>
          <textarea
            id="description"
            value={formData.description}
            onChange={(e) => updateFormData({ description: e.target.value })}
            className="text-area"
            placeholder="Describe the problem in detail, including context, scope, and why it matters..."
            required
            minLength={50}
            maxLength={3000}
            rows={6}
          />
          <small className="form-help">
            Provide a comprehensive description (50-3000 characters)
          </small>
        </div>

        <div className="form-group">
          <label htmlFor="functional-requirements">
            Functional Requirements <span className="required">*</span>
          </label>
          <TagInput
            id="functional-requirements"
            value={formData.functional_requirements}
            onChange={(requirements) => updateFormData({ functional_requirements: requirements })}
            placeholder="e.g., user authentication, real-time tracking, payment processing"
            maxTags={20}
            className="text-input"
            aria-label="Functional requirements"
          />
          <small className="form-help">
            List the key features and capabilities needed (1-20 requirements)
          </small>
        </div>

        <div className="form-group">
          <label htmlFor="target-users">
            Target Users <span className="required">*</span>
          </label>
          <TagInput
            id="target-users"
            value={formData.target_users}
            onChange={(users) => updateFormData({ target_users: users })}
            placeholder="e.g., small business owners, students, healthcare workers"
            maxTags={10}
            className="text-input"
            aria-label="Target users"
          />
          <small className="form-help">
            Who will benefit from this solution? (1-10 user groups)
          </small>
        </div>

        <div className="form-group">
          <label htmlFor="pain-points">
            Pain Points <span className="required">*</span>
          </label>
          <TagInput
            id="pain-points"
            value={formData.pain_points}
            onChange={(points) => updateFormData({ pain_points: points })}
            placeholder="e.g., high costs, time-consuming processes, lack of accessibility"
            maxTags={15}
            className="text-input"
            aria-label="Pain points"
          />
          <small className="form-help">
            What specific problems do users currently face? (1-15 pain points)
          </small>
        </div>

        <div className="form-actions">
          <button 
            type="submit" 
            className="primary-button submit-button"
            disabled={submissionState.isLoading}
          >
            {submissionState.isLoading ? "Submitting..." : "Submit Problem Space"}
          </button>
          <button 
            type="button" 
            className="secondary-button"
            onClick={handleReset}
            disabled={submissionState.isLoading}
          >
            Reset Form
          </button>
        </div>
      </form>
    </div>
  );
};

export default UserSubmissionForm;
