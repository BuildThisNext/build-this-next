import axios from "axios";
import { Firestore } from "@google-cloud/firestore";
import fs from "fs";
import path from "path";

const firestore = new Firestore();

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
    const response = await axios.request(options);

    // Validate response structure
    if (!response.data || !response.data.recentActivityArticles) {
      console.log("Raw API response:", response.data);
      throw new Error("Unexpected API response structure");
    }

    const articles: NewsArticle[] =
      response.data.recentActivityArticles?.activity || [];
    console.log("Fetched articles:", articles);
    await quickstart(articles);

    // Write the response data to a JSON file
    const filePath = path.join(__dirname, "newsData.json");
    fs.writeFileSync(filePath, JSON.stringify(articles, null, 2));
    console.log("API response data written to newsData.json");
  } catch (error) {
    console.error("Error in pullNews:", error);
    if (axios.isAxiosError(error)) {
      console.error("API Error Details:", error.response?.data);
    }
  }
}

async function quickstart(data: NewsArticle[]) {
  const currentDateTime = new Date().toISOString().replace(/[:.]/g, "-");
  const document = firestore.doc(`raw-news/${currentDateTime}`);

  await document.set({ data });
  console.log("Entered new data into the document");

  // Only read the document if you need to verify the write
  // await document.get();
  // console.log("Read the document");
}
