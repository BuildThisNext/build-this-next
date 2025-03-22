import dotenv from "dotenv";
dotenv.config();

import axios, { AxiosError } from "axios";
import { firestore } from "../config/firebase.config";
import { NewsArticle, NewsApiResponse } from "../types/news.types";

class NewsAPIError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "NewsAPIError";
  }
}

export default async function pullNews(): Promise<NewsArticle[]> {
  const startTime = Date.now();
  console.log("[PULL-NEWS] Starting news pull operation");

  try {
    const articles = await fetchArticles();
    await storeArticles(articles);

    const duration = Date.now() - startTime;
    console.log(`[PULL-NEWS] Operation completed in ${duration}ms`);
    console.log(`[PULL-NEWS] Total articles fetched: ${articles.length}`);

    return articles;
  } catch (error) {
    handleError(error);
    throw error;
  }
}

async function fetchArticles(): Promise<NewsArticle[]> {
  if (!process.env.EVENT_REGISTRY_API_KEY) {
    throw new NewsAPIError("API key is not configured");
  }

  console.log("[PULL-NEWS] Sending request to Event Registry API");
  const response = await axios.request<NewsApiResponse>({
    method: "POST",
    url: "https://eventregistry.org/api/v1/minuteStreamArticles",
    headers: {
      "Content-Type": "application/json",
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
      apiKey: process.env.EVENT_REGISTRY_API_KEY,
    },
  });

  if (!response.data?.recentActivityArticles) {
    console.log(
      "[PULL-NEWS] API Response:",
      JSON.stringify(response.data, null, 2)
    );
    throw new NewsAPIError("Invalid API response structure");
  }

  const articles = response.data.recentActivityArticles.activity || [];
  console.log(`[PULL-NEWS] Retrieved ${articles.length} articles`);
  console.log(
    `[PULL-NEWS] Sources breakdown: ${getSourcesBreakdown(articles)}`
  );

  return articles;
}

async function storeArticles(articles: NewsArticle[]): Promise<void> {
  const currentDateTime = new Date().toISOString().replace(/[:.]/g, "-");
  console.log(`[PULL-NEWS] Storing ${articles.length} articles in Firestore`);

  const document = firestore.doc(`raw-news/${currentDateTime}`);
  const startTime = Date.now();

  await document.set({
    data: articles,
    timestamp: new Date(),
    fetchedAt: currentDateTime,
    metadata: {
      articleCount: articles.length,
      sourcesBreakdown: getSourcesBreakdown(articles),
    },
  });

  const duration = Date.now() - startTime;
  console.log(`[PULL-NEWS] Storage completed in ${duration}ms`);
}

function getSourcesBreakdown(articles: NewsArticle[]): Record<string, number> {
  return articles.reduce((acc, article) => {
    const type = article.source.dataType;
    acc[type] = (acc[type] || 0) + 1;
    return acc;
  }, {} as Record<string, number>);
}

function handleError(error: unknown): void {
  if (error instanceof NewsAPIError) {
    console.error("[PULL-NEWS] API Error:", error.message);
  } else if (error instanceof AxiosError) {
    console.error("[PULL-NEWS] Network Error Details:", {
      status: error.response?.status,
      statusText: error.response?.statusText,
      data: error.response?.data,
      headers: error.response?.headers,
    });
  } else {
    console.error("[PULL-NEWS] Unexpected Error:", error);
  }
}
