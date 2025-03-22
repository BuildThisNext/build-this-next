import { Router } from "express";
import { newsRouter } from "./news";

const routes = Router();

routes.use("/news", newsRouter);

// Add a root route
routes.get("/", (req, res) => {
  res.json({ message: "API is working!" });
});

export { routes };
