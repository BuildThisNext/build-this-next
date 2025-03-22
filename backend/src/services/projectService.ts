import { generateProjectIdea } from "../utils/vertexAI";

interface ProjectRequest {
  projectPurpose: string;
  projectDuration: number;
  hoursPerWeek: string;
  projectTypes: {
    web: boolean;
    desktop: boolean;
    mobile: boolean;
    iotRobotics: boolean;
  };
  notes: string;
}

export async function generateProjectSuggestion(
  request: ProjectRequest
): Promise<string> {
  const prompt = `Generate a project idea based on these requirements:
    Purpose: ${request.projectPurpose}
    Duration: ${request.projectDuration} weeks
    Time commitment: ${request.hoursPerWeek} hours per week
    Project types: ${Object.entries(request.projectTypes)
      .filter(([_, value]) => value)
      .map(([key]) => key)
      .join(", ")}
    Additional notes: ${request.notes}`;

  return await generateProjectIdea(prompt);
}
