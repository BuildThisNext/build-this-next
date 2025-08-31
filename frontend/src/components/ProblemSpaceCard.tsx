import React, { useState } from "react";
import "../styles/ProblemSpaceCard.css";
import { ProblemSpace as ApiProblemSpace } from "../types/api";

interface ProblemSpaceCardProps {
  problemSpace: ApiProblemSpace;
}

const ProblemSpaceCard: React.FC<ProblemSpaceCardProps> = ({
  problemSpace,
}) => {
  const [isExpanded, setIsExpanded] = useState(false);
  const [showAllSolutions, setShowAllSolutions] = useState(false);

  const handleSelect = () => {
    console.log(`Selected problem space: ${problemSpace.problem_space_id}`);
    // Add your implementation for selecting a problem space
  };

  const handleExpandToggle = (e: React.MouseEvent) => {
    e.stopPropagation();
    setIsExpanded(!isExpanded);
  };

  const handleSolutionsToggle = (e: React.MouseEvent) => {
    e.stopPropagation();
    setShowAllSolutions(!showAllSolutions);
  };

  // Extract data
  const problemIdentification = problemSpace.problem_identification;
  const problemField = problemSpace.problem_field;
  const valueIdentification = problemSpace.value_identification;
  const solutionType = problemSpace.solution_type;
  const projectDuration = problemSpace.project_duration_estimator;

  // Helper functions
  const getEstimatedWeeks = () => {
    if (!projectDuration?.developer_hours) return null;
    const hours = projectDuration.developer_hours;
    if ('advanced_developer_5+yrs' in hours) {
      return Math.ceil(hours['advanced_developer_5+yrs'] / 40);
    }
    if ('novice_developer_2-5yrs' in hours) {
      return Math.ceil(hours['novice_developer_2-5yrs'] / 40);
    }
    if ('amateur_developer_0-2yrs' in hours) {
      return Math.ceil(hours['amateur_developer_0-2yrs'] / 40);
    }
    return null;
  };

  const truncateText = (text: string, maxLength: number = 120) => {
    if (text.length <= maxLength) return text;
    return text.slice(0, maxLength) + '...';
  };

  const weeks = getEstimatedWeeks();
  const solutionTypes = solutionType?.potential_solution_types || [];
  const displayedSolutions = showAllSolutions ? solutionTypes : solutionTypes.slice(0, 4);
  const remainingSolutionCount = solutionTypes.length - 4;

  return (
    <div className="problem-space-card">
      {/* Header with key metrics */}
      <div className="card-header">
        <div className="match-score-badge">
          {problemSpace.match_score?.toFixed(1) || 'N/A'}/10
        </div>
        <div className="header-content">
          <h3 className="card-title">{problemSpace.title}</h3>
          <div className="quick-stats">
            <span className="field-tag">{problemField?.primary_field || 'Unknown Field'}</span>
            {weeks && <span className="duration-tag">{weeks}w</span>}
            {projectDuration?.complexity_score && (
              <span className="complexity-tag">
                Complexity {projectDuration.complexity_score}/10
              </span>
            )}
          </div>
        </div>
      </div>

      {/* Main content */}
      <div className="card-body">
        <div className="problem-preview">
          <p className="problem-description">
            {(() => {
              if (!problemIdentification?.description) {
                return 'No problem description available';
              }
              return isExpanded
                ? problemIdentification.description
                : truncateText(problemIdentification.description);
            })()}
            {problemIdentification?.description && problemIdentification.description.length > 120 && (
              <button 
                className="expand-toggle"
                onClick={handleExpandToggle}
              >
                {isExpanded ? 'Show less' : 'Show more'}
              </button>
            )}
          </p>
        </div>

        {/* Value metrics - only if available */}
        {(valueIdentification?.value_score || valueIdentification?.originality_score || valueIdentification?.social_impact_score) && (
          <div className="value-metrics">
            {valueIdentification.value_score && (
              <div className="metric">
                <span className="metric-label">Value</span>
                <span className="metric-value">{valueIdentification.value_score}/10</span>
              </div>
            )}
            {valueIdentification.originality_score && (
              <div className="metric">
                <span className="metric-label">Originality</span>
                <span className="metric-value">{valueIdentification.originality_score}/10</span>
              </div>
            )}
            {valueIdentification.social_impact_score && (
              <div className="metric">
                <span className="metric-label">Impact</span>
                <span className="metric-value">{valueIdentification.social_impact_score}/10</span>
              </div>
            )}
          </div>
        )}

        {/* Solution types */}
        {solutionTypes.length > 0 && (
          <div className="solution-types">
            {displayedSolutions.map((type: string) => (
              <span key={type} className="solution-type-tag">
                {type.replace('_', ' ')}
              </span>
            ))}
            {remainingSolutionCount > 0 && (
              <button 
                className="more-indicator clickable"
                onClick={handleSolutionsToggle}
                aria-label={showAllSolutions ? "Show fewer solutions" : `Show ${remainingSolutionCount} more solutions`}
              >
                {showAllSolutions 
                  ? 'Show less' 
                  : `+${remainingSolutionCount} more`
                }
              </button>
            )}
          </div>
        )}

        {/* Reasoning - only show if expanded or if it's short */}
        {problemSpace.reasoning && (
          <div className={`reasoning ${isExpanded ? 'expanded' : ''}`}>
            <h4>Why this matches you:</h4>
            <p>
              {isExpanded || problemSpace.reasoning.length <= 100
                ? problemSpace.reasoning
                : truncateText(problemSpace.reasoning, 100)
              }
            </p>
          </div>
        )}
      </div>

      {/* Footer with action */}
      <div className="card-footer">
        <button 
          className="select-button"
          onClick={handleSelect}
          aria-label={`Select ${problemSpace.title}`}
        >
          <span>Select this project</span>
          <span className="arrow">→</span>
        </button>
      </div>
    </div>
  );
};

export default ProblemSpaceCard;