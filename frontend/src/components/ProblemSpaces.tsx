import React from "react";
import "../styles/ProblemSpaces.css";
import ProblemSpaceCard from "./ProblemSpaceCard";

const ProblemSpaces: React.FC = () => {
  const problemSpaces = [
    {
      id: "a",
      title: "Title of Problem Space A",
      requirements: [
        "Lorem ipsum dolor sit amet, consectetur adipiscing elit.",
        "Aenean tristique non libero ac dignissim.",
        "Maecenas turpis felis, aliquet sit amet vulputate in, mollis a massa",
      ],
    },
    {
      id: "b",
      title: "Title of Problem Space B",
      requirements: [
        "Lorem ipsum dolor sit amet, consectetur adipiscing elit.",
        "Aenean tristique non libero ac dignissim.",
        "Maecenas turpis felis, aliquet sit amet vulputate in, mollis a massa",
      ],
    },
    {
      id: "c",
      title: "Title of Problem Space C",
      requirements: [
        "Lorem ipsum dolor sit amet, consectetur adipiscing elit.",
        "Aenean tristique non libero ac dignissim.",
        "Maecenas turpis felis, aliquet sit amet vulputate in, mollis a massa",
      ],
    },
  ];

  return (
    <div className="problem-spaces-container">
      <h2 className="problem-spaces-title">Recommended Problem Spaces</h2>
      {problemSpaces.map((space) => (
        <ProblemSpaceCard key={space.id} problemSpace={space} />
      ))}
    </div>
  );
};

export default ProblemSpaces;
