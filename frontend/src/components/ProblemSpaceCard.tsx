import React, { useState } from "react";
import "../styles/ProblemSpaceCard.css";
import { ProblemSpace as ApiProblemSpace } from "../types/api";

interface ProblemSpaceCardProps {
  problemSpace: ApiProblemSpace;
  cardNumber: number; // For the numbered list
}

const ProblemSpaceCard: React.FC<ProblemSpaceCardProps> = ({
  problemSpace,
  cardNumber,
}) => {
  const [isExpanded, setIsExpanded] = useState(false);
  const [showAllSolutions, setShowAllSolutions] = useState(false);
  const [activeTab, setActiveTab] = useState<'overview' | 'requirements' | 'details'>('overview');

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

  const handleTabClick = (e: React.MouseEvent, tab: 'overview' | 'requirements' | 'details') => {
    e.stopPropagation();
    setActiveTab(tab);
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
    if ('advanced_developer_5+yrs' in hours && hours['advanced_developer_5+yrs'] !== undefined) {
      return Math.ceil(hours['advanced_developer_5+yrs'] / 40);
    }
    if (
      'novice_developer_2-5yrs' in hours &&
      typeof hours['novice_developer_2-5yrs'] === 'number' &&
      hours['novice_developer_2-5yrs'] !== null
    ) {
      return Math.ceil(hours['novice_developer_2-5yrs'] / 40);
    }
    if (
      'amateur_developer_0-2yrs' in hours &&
      typeof hours['amateur_developer_0-2yrs'] === 'number' &&
      hours['amateur_developer_0-2yrs'] !== null
    ) {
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
      {/* Header with card number and key info */}
      <div className="card-header">
        <div className="card-number">
          {cardNumber}
        </div>
        <div className="header-content">
          <h3 className="card-title">{problemSpace.title}</h3>
          <div className="quick-stats">
            <span className="field-tag">{problemField?.primary_field || 'Unknown Field'}</span>
            {weeks && <span className="duration-tag">{weeks}w</span>}
            {!!projectDuration?.complexity_score && (
              <span className="complexity-tag">
                Complexity {projectDuration.complexity_score}/10
              </span>
            )}
          </div>
        </div>
      </div>

      {/* Tab navigation */}
      <div className="card-tabs">
        <button 
          className={`tab ${activeTab === 'overview' ? 'active' : ''}`}
          onClick={(e) => handleTabClick(e, 'overview')}
        >
          Overview
        </button>
        <button 
          className={`tab ${activeTab === 'requirements' ? 'active' : ''}`}
          onClick={(e) => handleTabClick(e, 'requirements')}
        >
          Requirements
        </button>
        <button 
          className={`tab ${activeTab === 'details' ? 'active' : ''}`}
          onClick={(e) => handleTabClick(e, 'details')}
        >
          Details
        </button>
      </div>

      {/* Tab content */}
      <div className="card-body">
        {/* Overview Tab */}
        {activeTab === 'overview' && (
          <div className="tab-content">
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

            {/* Value metrics */}
            {(!!valueIdentification?.value_score || !!valueIdentification?.originality_score || !!valueIdentification?.social_impact_score) && (
              <div className="value-metrics">
                {!!valueIdentification?.value_score && (
                  <div className="metric">
                    <span className="metric-label">Value</span>
                    <span className="metric-value">{valueIdentification.value_score}/10</span>
                  </div>
                )}
                {valueIdentification?.originality_score != null && (
                  <div className="metric">
                    <span className="metric-label">Originality</span>
                    <span className="metric-value">{valueIdentification.originality_score}/10</span>
                  </div>
                )}
                {!!valueIdentification?.social_impact_score && (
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
                <h4 className="card-subtitle">Potential Solutions</h4>
                <div className="solution-tags">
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
              </div>
            )}
          </div>
        )}

        {/* Requirements Tab */}
        {activeTab === 'requirements' && (
          <div className="tab-content">
            {problemIdentification?.functional_requirements && problemIdentification.functional_requirements.length > 0 && (
              <div className="functional-requirements">
                <h4 className="card-subtitle">Functional Requirements</h4>
                <ul className="requirements-list">
                  {problemIdentification.functional_requirements.slice(0, isExpanded ? undefined : 5).map((req: string) => (
                    <li key={req} className="requirement-item">{req}</li>
                  ))}
                </ul>
                {problemIdentification.functional_requirements.length > 5 && (
                  <button 
                    className="expand-toggle"
                    onClick={handleExpandToggle}
                  >
                    {isExpanded ? 'Show less' : `Show all ${problemIdentification.functional_requirements.length} requirements`}
                  </button>
                )}
              </div>
            )}
          </div>
        )}

        {/* Details Tab */}
        {activeTab === 'details' && (
          <div className="tab-content">
            {/* Target Users */}
            {problemField?.target_users && problemField.target_users.length > 0 && (
              <div className="target-users">
                <h4 className="card-subtitle">Target Users</h4>
                <div className="user-tags">
                  {problemField.target_users.map((user: string) => (
                    <span key={user} className="user-tag">{user}</span>
                  ))}
                </div>
              </div>
            )}

            {/* Pain Points */}
            {!!problemIdentification?.pain_points && problemIdentification.pain_points.length > 0 && (
              <div className="pain-points">
                <h4 className="card-subtitle">Key Pain Points</h4>
                <ul className="pain-points-list">
                  {problemIdentification.pain_points.slice(0, isExpanded ? undefined : 5).map((point: string) => (
                    <li key={point} className="pain-point-item">{point}</li>
                  ))}
                </ul>
                {problemIdentification.pain_points.length > 5 && (
                  <button 
                    className="expand-toggle"
                    onClick={handleExpandToggle}
                  >
                    {isExpanded ? 'Show less' : `Show all ${problemIdentification.pain_points.length} pain points`}
                  </button>
                )}
              </div>
            )}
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
          <span>Claim and print this project</span>
          <span className="arrow">→</span>
        </button>
      </div>
    </div>
  );
};

export default ProblemSpaceCard;