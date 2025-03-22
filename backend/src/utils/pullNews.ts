import dotenv from "dotenv";
dotenv.config();

import axios from "axios";
import { Firestore } from "@google-cloud/firestore";
import fs from "fs";
import path from "path";

// Initialize Firestore with credentials
const firestore = new Firestore({
  projectId: process.env.FIREBASE_PROJECT_ID,
  credentials: {
    client_email: process.env.FIREBASE_CLIENT_EMAIL,
    private_key: process.env.FIREBASE_PRIVATE_KEY?.replace(/\\n/g, "\n"),
  },
});

interface NewsArticle {
  uri: string;
  url: string;
  title: string;
  body: string;
  source: {
    uri: string;
    dataType: string;
    title: string;
  };
  date: string;
  time: string;
  sentiment: number;
}

/**
 * Fetches recent news articles from the Event Registry API.
 *
 * This function sends a POST request to the Event Registry API to retrieve
 * recent news articles in English with a sentiment score between 0.5 and 1.
 * The articles are filtered to include news, press releases, and blog posts
 * from sources ranked in the 0 to 50 percentile.
 *
 * @returns {Promise<void>} A promise that resolves when the news articles are successfully fetched and processed.
 *
 * @throws {Error} Throws an error if the request fails or if there is an issue processing the response.
 */
export default async function pullNews() {
  console.log("[PULL-NEWS] Starting news pull operation");

  const options = {
    method: "POST",
    url: "https://eventregistry.org/api/v1/minuteStreamArticles",
    headers: {
      "Content-Type": "application/json",
      "User-Agent": "insomnia/10.3.0",
    },
    data: {
      query: {
        $query: { lang: "eng" },
        $filter: {
          dataType: ["news", "pr", "blog"],
          startSourceRankPercentile: 0,
          endSourceRankPercentile: 50,
          minSentiment: 0.5,
          maxSentiment: 1,
        },
      },
      recentActivityArticlesUpdatesAfterMinsAgo: 30,
      apiKey: "08ac21f3-958a-4aa3-9a79-9ed3e72fb9d3",
    },
  };

  try {
    console.log("[PULL-NEWS] Fetching articles from API");
    const response = await axios.request(options);

    // Validate response structure
    if (!response.data || !response.data.recentActivityArticles) {
      console.log("[PULL-NEWS] Unexpected API response:", response.data);
      throw new Error("Unexpected API response structure");
    }

    const articles: NewsArticle[] =
      response.data.recentActivityArticles?.activity || [];
    console.log(`[PULL-NEWS] Fetched ${articles.length} articles`);

    // Store in Firestore
    const currentDateTime = new Date().toISOString().replace(/[:.]/g, "-");
    const document = firestore.doc(`raw-news/${currentDateTime}`);

    console.log("[PULL-NEWS] Storing articles in Firestore");
    await document.set({
      data: articles,
      timestamp: new Date(),
      fetchedAt: currentDateTime,
    });
    console.log("[PULL-NEWS] Successfully stored in Firestore");

    // Write to local file for debugging
    const filePath = path.join(__dirname, "../../../logs/newsData.json");
    fs.mkdirSync(path.dirname(filePath), { recursive: true });
    fs.writeFileSync(filePath, JSON.stringify(articles, null, 2));
    console.log("[PULL-NEWS] Debug data written to logs/newsData.json");

    return articles;
  } catch (error) {
    console.error("[PULL-NEWS] Error:", error);
    if (axios.isAxiosError(error)) {
      console.error("[PULL-NEWS] API Error Details:", error.response?.data);
    }
    throw error;
  }
}
