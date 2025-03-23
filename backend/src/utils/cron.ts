import cron from "node-cron";
import pullNews from "./pullNews";

export const initCronJobs = () => {
  // Schedule pullNews to run every 30 minutes
  cron.schedule("*/30 * * * *", async () => {
    console.log("Running scheduled news pull...");
    try {
      await pullNews();
    } catch (error) {
      console.error("Scheduled news pull failed:", error);
    }
  });

  console.log("Cron jobs initialized");
};
