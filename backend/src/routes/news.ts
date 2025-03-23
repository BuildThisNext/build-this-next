import { Router, Request, Response } from "express";
import pullNews from "../utils/pullNews";

export const newsRouter = Router();

newsRouter.get("/pull", async (req: Request, res: Response) => {
  console.log("[NEWS] Manual pull request received");

  try {
    console.log("[NEWS] Starting manual news pull...");
    await pullNews();
    console.log("[NEWS] Manual news pull completed successfully");
    res.json({ success: true, message: "News pull completed successfully" });
  } catch (error) {
    console.error("[NEWS] Manual news pull failed:", error);
    res.status(500).json({
      success: false,
      message: "News pull failed",
      error: error instanceof Error ? error.message : String(error),
    });
  }
});
