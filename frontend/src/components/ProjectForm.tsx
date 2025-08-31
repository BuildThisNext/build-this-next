import React, { useState } from "react";
import "../styles/ProjectForm.css";

interface ProjectFormProps {
  onSubmit: () => void;
}

const ProjectForm: React.FC<ProjectFormProps> = ({ onSubmit }) => {
  const [projectPurpose, setProjectPurpose] = useState<string>(
    "I want to take part in a competitiond."
  );
  const [projectDuration, setProjectDuration] = useState<number>(4); // 2-8 weeks slider
  const [hoursPerWeek, setHoursPerWeek] = useState<number>(10);
  const [projectTypes, setProjectTypes] = useState<{
    web: boolean;
    desktop: boolean;
    mobile: boolean;
    iotRobotics: boolean;
    aiMl: boolean;
    other: boolean;
  }>({
    web: true,
    desktop: false,
    mobile: true,
    iotRobotics: true,
    aiMl: false,
    other: false,
  });

  const handleCheckboxChange = (type: keyof typeof projectTypes) => {
    setProjectTypes({
      ...projectTypes,
      [type]: !projectTypes[type],
    });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    try {
      const response = await fetch("http://localhost:8000/api/projects/ideas", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          projectPurpose,
          projectDuration,
          hoursPerWeek,
          projectTypes,
        }),
      });

      if (!response.ok) {
        throw new Error("Failed to submit project request");
      }

      onSubmit();
    } catch (error) {
      console.error("Error submitting project form:", error);
      // TODO: Add error handling UI
    }
  };

  const formatWeeks = (weeks: number): string => {
    if (weeks === 1) return "1 week";
    if (weeks >= 52) return ">52 weeks";
    return `${weeks} weeks`;
  };

  return (
    <div className="form-container">
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label htmlFor="project-purpose">
            Why are you starting a project?
          </label>
          <div className="select-wrapper">
            <select
              id="project-purpose"
              value={projectPurpose}
              onChange={(e) => setProjectPurpose(e.target.value)}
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
              value={projectDuration}
              onChange={(e) => setProjectDuration(parseInt(e.target.value))}
              className="slider"
            />
            <span className="slider-value">{formatWeeks(projectDuration)}</span>
          </div>
        </div>

        <div className="form-group">
          <label htmlFor="hours-per-week">
            How many hours can you set aside per week?
          </label>
          <input
            type="number"
            id="hours-per-week"
            value={hoursPerWeek}
            onChange={(e) => setHoursPerWeek(Number(e.target.value))}
            className="text-input"
            max={168}
            min={1}
          />
        </div>

        <div className="form-group">
          <label>
            What kind of project would you like to take on? (Select all that
            apply)
          </label>
          <div className="checkbox-group">
            <div className="checkbox-item">
              <input
                type="checkbox"
                id="web"
                checked={projectTypes.web}
                onChange={() => handleCheckboxChange("web")}
              />
              <label htmlFor="web">Web</label>
            </div>

            <div className="checkbox-item">
              <input
                type="checkbox"
                id="desktop"
                checked={projectTypes.desktop}
                onChange={() => handleCheckboxChange("desktop")}
              />
              <label htmlFor="desktop">Desktop</label>
            </div>

            <div className="checkbox-item">
              <input
                type="checkbox"
                id="mobile"
                checked={projectTypes.mobile}
                onChange={() => handleCheckboxChange("mobile")}
              />
              <label htmlFor="mobile">Mobile</label>
            </div>

            <div className="checkbox-item">
              <input
                type="checkbox"
                id="iot-robotics"
                checked={projectTypes.iotRobotics}
                onChange={() => handleCheckboxChange("iotRobotics")}
              />
              <label htmlFor="iot-robotics">IoT/Robotics</label>
            </div> 
            
            <div className="checkbox-item">
              <input
                type="checkbox"
                id="ai-ml"
                checked={projectTypes.aiMl}
                onChange={() => handleCheckboxChange("aiMl")}
              />
              <label htmlFor="ai-ml">AI/ML</label>
            </div>

            <div className="checkbox-item">
              <input
                type="checkbox"
                id="other"
                checked={projectTypes.other}
                onChange={() => handleCheckboxChange("other")}
              />
              <label htmlFor="other">Other</label>
            </div>
          </div>
        </div>

       
        <div className="form-actions">
          <button type="submit" className="primary-button generate-button">
            Generate Ideas
          </button>
        </div>
      </form>
    </div>
  );
};

export default ProjectForm;
