import React from "react";
import "../styles/ProjectForm.css";
import { useProjectForm } from "../hooks/useProjectForm";
import ErrorDisplay from "./ErrorDisplay";
import LoadingSpinner from "./LoadingSpinner";
import { ProblemSpacesResponse, SkillLevel } from "../types/api";

interface ProjectFormProps {
  onSubmit: (result: ProblemSpacesResponse) => void;
  onStartSubmit?: () => void;
}

const ProjectForm: React.FC<ProjectFormProps> = ({ onSubmit, onStartSubmit }) => {
  const {
    formData,
    updateFormData,
    isLoading,
    error,
    result,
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
    
    // Notify parent that submission is starting
    if (onStartSubmit) {
      onStartSubmit();
    }
    
    await submitForm();
    
    // If successful, call the onSubmit callback with the result
    if (result) {
      onSubmit(result);
    }
  };

  const formatWeeks = (weeks: number): string => {
    if (weeks === 1) return "1 week";
    if (weeks >= 52) return ">52 weeks";
    return `${weeks} weeks`;
  };

  // Show loading spinner if form is submitting
  if (isLoading) {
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
          error={error} 
          onDismiss={clearError}
          className="form-error"
        />

        <div className="form-group">
          <label htmlFor="project-purpose">
            Why are you starting a project?
          </label>
          <div className="select-wrapper">
            <select
              id="project-purpose"
              value={formData.projectPurpose}
              onChange={(e) => updateFormData({ projectPurpose: e.target.value })}
            >
              <option value="I want to take part in a competition.">
                I want to take part in a competition.
              </option>
              <option value="I want to learn new skills.">
                I want to learn new skills.
              </option>
              <option value="I want to build a portfolio project.">
                I want to build a portfolio project.
              </option>
              <option value="I want to solve a problem.">
                I want to solve a problem.
              </option>
            </select>
          </div>
        </div>

        <div className="form-group">
          <label htmlFor="project-duration">
            How much time do you have to complete the project?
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
            How many hours can you set aside per week?
          </label>
          <input
            type="number"
            id="hours-per-week"
            value={formData.hoursPerWeek}
            onChange={(e) => updateFormData({ hoursPerWeek: Number(e.target.value) })}
            className="text-input"
            max={168}
            min={1}
          />
        </div>

        <div className="form-group">
          <label htmlFor="experience-level">
            What's your development experience level?
          </label>
          <div className="select-wrapper">
            <select
              id="experience-level"
              value={formData.experienceLevel}
              onChange={(e) => updateFormData({ experienceLevel: e.target.value as SkillLevel })}
            >
              <option value="amateur">Amateur (0-2 years experience)</option>
              <option value="novice">Novice (2-5 years experience)</option>
              <option value="advanced">Advanced (5+ years experience)</option>
            </select>
          </div>
          <small className="form-help">
            This helps match you with projects appropriate for your skill level.
          </small>
        </div>

        <div className="form-group">
          <label htmlFor="project-types">
            What kind of project would you like to take on? (Select all that
            apply)
          </label>
          <div className="checkbox-group" id="project-types">
            <div className="checkbox-item">
              <input
                type="checkbox"
                id="web"
                checked={formData.projectTypes.web}
                onChange={() => handleCheckboxChange("web")}
              />
              <label htmlFor="web">Web</label>
            </div>

            <div className="checkbox-item">
              <input
                type="checkbox"
                id="desktop"
                checked={formData.projectTypes.desktop}
                onChange={() => handleCheckboxChange("desktop")}
              />
              <label htmlFor="desktop">Desktop</label>
            </div>

            <div className="checkbox-item">
              <input
                type="checkbox"
                id="mobile"
                checked={formData.projectTypes.mobile}
                onChange={() => handleCheckboxChange("mobile")}
              />
              <label htmlFor="mobile">Mobile</label>
            </div>

            <div className="checkbox-item">
              <input
                type="checkbox"
                id="iot-robotics"
                checked={formData.projectTypes.iotRobotics}
                onChange={() => handleCheckboxChange("iotRobotics")}
              />
              <label htmlFor="iot-robotics">IoT/Robotics</label>
            </div> 
            
            <div className="checkbox-item">
              <input
                type="checkbox"
                id="ai-ml"
                checked={formData.projectTypes.aiMl}
                onChange={() => handleCheckboxChange("aiMl")}
              />
              <label htmlFor="ai-ml">AI/ML</label>
            </div>

            <div className="checkbox-item">
              <input
                type="checkbox"
                id="other"
                checked={formData.projectTypes.other}
                onChange={() => handleCheckboxChange("other")}
              />
              <label htmlFor="other">Other</label>
            </div>
          </div>
        </div>

        <div className="form-group">
          <label htmlFor="interests">
            What are your interests? (Optional - helps match you with relevant problem spaces)
          </label>
          <textarea
            id="interests"
            value={formData.interests.join(', ')}
            onChange={(e) => updateFormData({ 
              interests: e.target.value.split(',').map(s => s.trim()).filter(s => s.length > 0)
            })}
            className="text-input"
            placeholder="e.g., healthcare, education, sustainability, AI, social impact"
            rows={2}
          />
          <small className="form-help">
            Enter keywords separated by commas. These help match you with problem spaces in your areas of interest.
          </small>
        </div>

        <div className="form-group">
          <label htmlFor="industry-tags">
            Any specific industries you're interested in? (Optional)
          </label>
          <textarea
            id="industry-tags"
            value={formData.industryTags.join(', ')}
            onChange={(e) => updateFormData({ 
              industryTags: e.target.value.split(',').map(s => s.trim()).filter(s => s.length > 0)
            })}
            className="text-input"
            placeholder="e.g., Healthcare, Education, Finance, Technology"
            rows={2}
          />
          <small className="form-help">
            Enter industry names separated by commas. This helps filter problem spaces by industry.
          </small>
        </div>

        <div className="form-actions">
          <button 
            type="submit" 
            className="primary-button generate-button"
            disabled={isLoading}
          >
            {isLoading ? "Generating..." : "Generate Ideas"}
          </button>
        </div>
      </form>
    </div>
  );
};

export default ProjectForm;
