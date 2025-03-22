import { Router } from "express";

const routes = Router();

// routes.use("/temp",tempRouter);

// Add a root route
routes.get("/", (req, res) => {
  res.json({ message: "API is working!" });
});

export { routes };
