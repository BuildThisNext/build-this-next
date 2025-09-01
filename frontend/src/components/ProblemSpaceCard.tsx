import React, { useState } from "react";
import "../styles/ProblemSpaceCard.css";
import { ProblemSpace as ApiProblemSpace } from "../types/api";
import { apiService, ApiError } from "../services/api";

interface ProblemSpaceCardProps {
  problemSpace: ApiProblemSpace;
  cardNumber: number;
  onClaim?: (problemSpaceId: string) => void;
}

const ProblemSpaceCard: React.FC<ProblemSpaceCardProps> = ({
  problemSpace,
  cardNumber,
  onClaim,
}) => {
  const [isExpanded, setIsExpanded] = useState(false);
  const [showAllSolutions, setShowAllSolutions] = useState(false);
  const [activeTab, setActiveTab] = useState<'overview' | 'requirements' | 'details'>('overview');
  const [isClaiming, setIsClaiming] = useState(false);
  const [isClaimed, setIsClaimed] = useState(false);

  const handleClaimAndPrint = async () => {
    try {
      setIsClaiming(true);
      
      await claimProject();
      
      const markdownContent = generateMarkdown();
      downloadMarkdown(markdownContent, `${problemSpace.title.replace(/[^a-z0-9]/gi, '_').toLowerCase()}.md`);
      
      setIsClaimed(true);
      setTimeout(() => {
        onClaim?.(problemSpace.problem_space_id);
      }, 1500);
      
    } catch (error) {
      console.error('Error claiming and printing project:', error);
      let errorMessage = 'Failed to claim project';
      
      if (error instanceof ApiError) {
        if (error.status === 404) {
          errorMessage = 'This project has already been claimed or no longer exists';
        } else if (error.status === 500) {
          errorMessage = 'Server error - please try again later';
        } else {
          errorMessage = error.message;
        }
      }
      
      alert(errorMessage);
    } finally {
      setIsClaiming(false);
    }
  };

  const generateMarkdown = () => {
    const problemIdentification = problemSpace.problem_identification;
    const problemField = problemSpace.problem_field;
    const valueIdentification = problemSpace.value_identification;
    const solutionType = problemSpace.solution_type;
    const projectDuration = problemSpace.project_duration_estimator;

    const weeks = getEstimatedWeeks();

    let markdown = `# ${problemSpace.title}\n\n`;
    
    markdown += `## Project Overview\n\n`;
    markdown += `${problemIdentification?.description || 'No description available'}\n\n`;
    
    if (weeks) {
      markdown += `**Estimated Duration:** ${weeks} weeks\n\n`;
    }
    
    if (projectDuration?.complexity_score) {
      markdown += `**Complexity Score:** ${projectDuration.complexity_score}/10\n\n`;
    }

    if (problemField?.primary_field) {
      markdown += `**Primary Field:** ${problemField.primary_field}\n\n`;
    }

    if (valueIdentification?.value_score) {
      markdown += `**Value Score:** ${valueIdentification.value_score}/10\n\n`;
    }

    markdown += generateRequirementsSection(problemIdentification);
    markdown += generatePainPointsSection(problemIdentification);
    markdown += generateTargetUsersSection(problemField);
    markdown += generateSolutionTypesSection(solutionType);
    markdown += generateComplexityFactorsSection(projectDuration);
    markdown += generateRiskFactorsSection(projectDuration);

    markdown += `---\n\n`;
    markdown += `*Generated on ${new Date().toLocaleDateString()} by BuildThisNext*\n`;

    return markdown;
  };

  const generateRequirementsSection = (problemIdentification: ApiProblemSpace['problem_identification']) => {
    if (!problemIdentification?.functional_requirements?.length) return '';
    
    let section = `## Functional Requirements\n\n`;
    problemIdentification.functional_requirements.forEach((req: string) => {
      section += `- [ ] ${req}\n`;
    });
    return section + `\n`;
  };

  const generatePainPointsSection = (problemIdentification: ApiProblemSpace['problem_identification']) => {
    if (!problemIdentification?.pain_points?.length) return '';
    
    let section = `## Key Pain Points\n\n`;
    problemIdentification.pain_points.forEach((point: string) => {
      section += `- ${point}\n`;
    });
    return section + `\n`;
  };

  const generateTargetUsersSection = (problemField: ApiProblemSpace['problem_field']) => {
    if (!problemField?.target_users?.length) return '';
    
    let section = `## Target Users\n\n`;
    problemField.target_users.forEach((user: string) => {
      section += `- ${user}\n`;
    });
    return section + `\n`;
  };

  const generateSolutionTypesSection = (solutionType: ApiProblemSpace['solution_type']) => {
    if (!solutionType?.potential_solution_types?.length) return '';
    
    let section = `## Potential Solution Types\n\n`;
    solutionType.potential_solution_types.forEach((type: string) => {
      section += `- ${type.replace('_', ' ')}\n`;
    });
    return section + `\n`;
  };

  const generateComplexityFactorsSection = (projectDuration: ApiProblemSpace['project_duration_estimator']) => {
    if (!projectDuration?.complexity_factors?.length) return '';
    
    let section = `## Complexity Factors\n\n`;
    projectDuration.complexity_factors.forEach((factor: string) => {
      section += `- ${factor}\n`;
    });
    return section + `\n`;
  };

  const generateRiskFactorsSection = (projectDuration: ApiProblemSpace['project_duration_estimator']) => {
    if (!projectDuration?.risk_factors?.length) return '';
    
    let section = `## Risk Factors\n\n`;
    projectDuration.risk_factors.forEach((risk: string) => {
      section += `- ${risk}\n`;
    });
    return section + `\n`;
  };

  const downloadMarkdown = (content: string, filename: string) => {
    const blob = new Blob([content], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  };

  const claimProject = async () => {
    try {
      console.log(`Claiming project: ${problemSpace.problem_space_id}`);
      const response = await apiService.claimProblemSpace(problemSpace.problem_space_id);
      console.log('Project claimed successfully:', response);
      return response;
    } catch (error) {
      console.error('Error claiming project:', error);
      throw error;
    }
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

  const problemIdentification = problemSpace.problem_identification;
  const problemField = problemSpace.problem_field;
  const valueIdentification = problemSpace.value_identification;
  const solutionType = problemSpace.solution_type;
  const projectDuration = problemSpace.project_duration_estimator;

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

  // implemented the following to avoid nested ternary warning
  let buttonText: string;
  if (isClaimed) {
    buttonText = '✓ Claimed successfully!';
  } else if (isClaiming) {
    buttonText = 'Claiming...';
  } else {
    buttonText = 'Claim and print this project';
  }

  return (
    <div className="problem-space-card">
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

      <div className="card-body">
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

        {activeTab === 'details' && (
          <div className="tab-content">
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

      <div className="card-footer">
        <button 
          className="select-button"
          onClick={handleClaimAndPrint}
          disabled={isClaiming || isClaimed}
          aria-label={`Select ${problemSpace.title}`}
        >
          <span>
            {buttonText}
          </span>
          <span className="arrow">→</span>
        </button>
      </div>
    </div>
  );
};

export default ProblemSpaceCard;