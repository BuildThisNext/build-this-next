import React from "react";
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
  const handleSelect = () => {
    console.log(`Selected problem space: ${problemSpace.id}`);
    // Add your implementation for selecting a problem space
  };

  return (
    <div className="problem-space-card">
      <div className="problem-space-header">
        <div className="info-icon">ⓘ</div>
        <h3 className="problem-space-title">{problemSpace.title}</h3>
      </div>
      <div className="problem-space-content">
        <p className="requirements-title">Functional Requirements:</p>
        <ol className="requirements-list">
          {problemSpace.requirements.map((requirement, index) => (
            <li key={index}>{requirement}</li>
          ))}
        </ol>
        <button className="select-button" onClick={handleSelect}>
          Select
        </button>
      </div>
    </div>
  );
};

export default ProblemSpaceCard;
