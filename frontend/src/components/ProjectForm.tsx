import React from "react";
import "../styles/ProjectForm.css";
import { useProjectForm } from "../hooks/useProjectForm";
import ErrorDisplay from "./ErrorDisplay";
import LoadingSpinner from "./LoadingSpinner";
import TagInput from "./TagInput";
import { ProblemSpacesResponse, SkillLevel } from "../types/api";
import { EXPERIENCE_LEVEL_OPTIONS, PROJECT_GOAL_OPTIONS, PROJECT_TYPE_OPTIONS, FORM_VALIDATION_RULES } from "../types/constants";

interface ProjectFormProps {
  onSubmit: (result: ProblemSpacesResponse) => void;
  onStartSubmit?: () => void;
}

const ProjectForm: React.FC<ProjectFormProps> = ({ onSubmit, onStartSubmit }) => {
  const {
    formData,
    updateFormData,
    submissionState,
    submitForm,
    clearError,
  } = useProjectForm();

  const handleCheckboxChange = (type: keyof typeof formData.projectTypes) => {
    updateFormData({
      projectTypes: {
        ...formData.projectTypes,
        [type]: !formData.projectTypes[type],
      },
    });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (onStartSubmit) {
      onStartSubmit();
    }
    
    const response = await submitForm();
    
    if (response) {
      onSubmit(response);
    }
  };

  const formatWeeks = (weeks: number): string => {
    if (weeks === 1) return "1 week";
    if (weeks >= 52) return ">52 weeks";
    return `${weeks} weeks`;
  };

  if (submissionState.isLoading) {
    return (
      <div className="form-container">
        <LoadingSpinner 
          size="large" 
          message="Generating project ideas..." 
        />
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
          <label htmlFor="project-goal">
            Why are you starting a project? <span className="text-error">*</span>
          </label>
          <div className="select-wrapper">
            <select
              id="project-goal"
              value={formData.projectGoal}
              onChange={(e) => updateFormData({ projectGoal: e.target.value })}
            >
              {PROJECT_GOAL_OPTIONS.map(option => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="form-group">
          <label htmlFor="project-duration">
            How much time do you have to complete the project? <span className="text-error">*</span>
          </label>
          <div className="slider-container">
            <input
              type="range"
              id="project-duration"
              min="1"
              max="52"
              step="1"
              value={formData.projectDuration}
              onChange={(e) => updateFormData({ projectDuration: parseInt(e.target.value) })}
              className="slider"
            />
            <span className="slider-value">{formatWeeks(formData.projectDuration)}</span>
          </div>
        </div>

        <div className="form-group">
          <label htmlFor="hours-per-week">
            How many hours can you set aside per week? <span className="text-error">*</span>
          </label>
                      <input
              type="number"
              id="hours-per-week"
              value={formData.hoursPerWeek}
              onChange={(e) => updateFormData({ hoursPerWeek: Number(e.target.value) })}
              className="text-input"
              max={FORM_VALIDATION_RULES.HOURS_PER_WEEK.max}
              min={FORM_VALIDATION_RULES.HOURS_PER_WEEK.min}
            />
        </div>

        <div className="form-group">
          <label htmlFor="experience-level">
            What is your experience level? <span className="text-error">*</span>
          </label>
          <div className="select-wrapper">
            <select
              id="experience-level"
              value={formData.experienceLevel}
              onChange={(e) => updateFormData({ experienceLevel: e.target.value as SkillLevel })}
            >
              {EXPERIENCE_LEVEL_OPTIONS.map(option => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="form-group">
          <label htmlFor="project-types">
            What kind of project would you like to take on? (Select all that
            apply) <span className="text-error">*</span>
          </label>
          <div className="checkbox-group" id="project-types">
            {PROJECT_TYPE_OPTIONS.map(option => (
              <div key={option.key} className="checkbox-item">
                <input
                  type="checkbox"
                  id={option.key}
                  checked={formData.projectTypes[option.key as keyof typeof formData.projectTypes]}
                  onChange={() => handleCheckboxChange(option.key as keyof typeof formData.projectTypes)}
                />
                <label htmlFor={option.key}>{option.label}</label>
              </div>
            ))}
          </div>
        </div>

        <div className="form-group">
          <label htmlFor="interests">
            What are your interests? (Optional - helps match you with relevant problem spaces)
          </label>
          <TagInput
            id="interests"
            value={formData.interests}
            onChange={(interests) => updateFormData({ interests })}
            placeholder="e.g., healthcare, education, sustainability, AI, social impact"
            maxTags={10}
            className="text-input"
            aria-label="Interests"
          />
          <small className="form-help">
            Type keywords and press Enter or comma to add them. Click the × to remove tags.
          </small>
        </div>

        <div className="form-group">
          <label htmlFor="industry-tags">
            Any specific industries you're interested in? (Optional)
          </label>
          <TagInput
            id="industry-tags"
            value={formData.industryTags}
            onChange={(industryTags) => updateFormData({ industryTags })}
            placeholder="e.g., Healthcare, Education, Finance, Technology"
            maxTags={8}
            className="text-input"
            aria-label="Industry tags"
          />
          <small className="form-help">
            Type industry names and press Enter or comma to add them. Click the × to remove tags.
          </small>
        </div>

        <div className="form-actions">
          <button 
            type="submit" 
            className="primary-button generate-button"
            disabled={submissionState.isLoading}
          >
            {submissionState.isLoading ? "Generating..." : "Generate Ideas"}
          </button>
        </div>
      </form>
    </div>
  );
};

export default ProjectForm;
