import React from "react";
import "../styles/ProblemSpaces.css";
import ProblemSpaceCard from "./ProblemSpaceCard";
import { ProblemSpace } from "../types/api";

interface ProblemSpacesProps {
  problemSpaces: ProblemSpace[];
  onClaim?: (problemSpaceId: string) => void;
}

const ProblemSpaces: React.FC<ProblemSpacesProps> = ({ problemSpaces, onClaim }) => {
  if (!problemSpaces || problemSpaces.length === 0) {
    return (
      <div className="problem-spaces-container">
        <h2 className="problem-spaces-title">No Problem Spaces Found</h2>
        <p className="no-results-message">
          No problem spaces match your current criteria. Try adjusting your preferences and try again.
        </p>
      </div>
    );
  }

  return (
    <div className="problem-spaces-container">
      <h2 className="problem-spaces-title">
        Recommended Problem Spaces ({problemSpaces.length})
      </h2>
      {problemSpaces.map((space, index) => (
        <ProblemSpaceCard
          key={space.problem_space_id}
          problemSpace={space}
          cardNumber={index + 1}
          onClaim={onClaim}
        />
      ))}
    </div>
  );
};

export default ProblemSpaces;
