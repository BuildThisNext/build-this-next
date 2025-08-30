import React, { useState } from "react";
import "../styles/ProblemSpaceCard.css";

interface ProblemSpace {
  id: string;
  title: string;
  requirements: string[];
}

interface ProblemSpaceCardProps {
  problemSpace: ProblemSpace;
}

const ProblemSpaceCard: React.FC<ProblemSpaceCardProps> = ({
  problemSpace,
}) => {
  const [isHovered, setIsHovered] = useState(false);

  const handleSelect = () => {
    console.log(`Selected problem space: ${problemSpace.id}`);
    // Add your implementation for selecting a problem space
  };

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
      </div>
      <div className="problem-space-content">
        <p className="requirements-title">Functional Requirements:</p>
        <ol className="requirements-list">
          {problemSpace.requirements.map((requirement, index) => (
            <li key={`${problemSpace.id}-requirement-${index}`} className="requirement-item">
              {requirement}
            </li>
          ))}
        </ol>
        <div
          className="select-button"
          aria-label={`Select ${problemSpace.title}`}
        >
          <span className="button-text">Select</span>
          <span className="button-icon">→</span>
        </div>
      </div>
    </button>
  );
};

export default ProblemSpaceCard;
