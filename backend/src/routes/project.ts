import { Router, Request, Response } from "express";
import { ProjectRequest } from "../types/project.types";
import { generateProjectSuggestion } from "../services/projectService";

export const projectsRouter = Router();

projectsRouter.post("/ideas", async (req: Request, res: Response) => {
  try {
    const projectIdea = await generateProjectSuggestion(req.body);
    res.json({ idea: projectIdea });
  } catch (error) {
    console.error("Error generating project idea:", error);
    res.status(500).json({ error: "Failed to generate project idea" });
  }
});
