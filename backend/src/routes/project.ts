import { Router, Request, Response } from "express";
import { ProjectRequest } from "../types/project.types";

export const projectsRouter = Router();

projectsRouter.post("/ideas", async (req: Request, res: Response) => {});
