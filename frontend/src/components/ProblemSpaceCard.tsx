import React, { useState } from "react";
import "../styles/ProblemSpaceCard.css";
import { ProblemSpace as ApiProblemSpace } from "../types/api";

interface ProblemSpaceCardProps {
  problemSpace: ApiProblemSpace;
}

const ProblemSpaceCard: React.FC<ProblemSpaceCardProps> = ({
  problemSpace,
}) => {
  const [isHovered, setIsHovered] = useState(false);

  const handleSelect = () => {
    console.log(`Selected problem space: ${problemSpace.problem_space_id}`);
    // Add your implementation for selecting a problem space
  };

  // Extract problem identification details
  const problemIdentification = problemSpace.problem_identification;
  const problemField = problemSpace.problem_field;
  const valueIdentification = problemSpace.value_identification;
  const solutionType = problemSpace.solution_type;
  const projectDuration = problemSpace.project_duration_estimator;

  return (
    <button
      className={`problem-space-card ${isHovered ? "hovered" : ""}`}
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={() => setIsHovered(false)}
      onClick={handleSelect}
      aria-label={`Select problem space: ${problemSpace.title}`}
    >
      <div className="problem-space-header">
        <div className="info-icon">{isHovered ? "✓" : "ⓘ"}</div>
        <h3 className="problem-space-title">{problemSpace.title}</h3>
        <div className="match-score">
          Match: {problemSpace.match_score.toFixed(1)}/10
        </div>
      </div>
      <div className="problem-space-content">
        <div className="problem-details">
          <div className="detail-section">
            <h4>Problem</h4>
            <p>{problemIdentification?.problem_statement || 'No problem statement available'}</p>
          </div>
          
          <div className="detail-section">
            <h4>Field</h4>
            <p>{problemField?.field_name || 'No field specified'}</p>
          </div>
          
          <div className="detail-section">
            <h4>Value</h4>
            <p>{valueIdentification?.value_statement || 'No value statement available'}</p>
          </div>
          
          <div className="detail-section">
            <h4>Solution Type</h4>
            <p>{solutionType?.solution_type || 'No solution type specified'}</p>
          </div>
          
          <div className="detail-section">
            <h4>Duration</h4>
            <p>{projectDuration?.estimated_weeks || 'Unknown'} weeks</p>
          </div>
        </div>
        
        <div className="reasoning">
          <h4>Why this matches you:</h4>
          <p>{problemSpace.reasoning}</p>
        </div>
        
        <div
          className="select-button"
          aria-label={`Select ${problemSpace.title}`}
        >
          <span className="button-text">Select</span>
          <span className="button-icon">&rarr;</span>
        </div>
      </div>
    </button>
  );
};

export default ProblemSpaceCard;
