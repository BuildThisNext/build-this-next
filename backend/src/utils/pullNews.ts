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

class FirestoreError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "FirestoreError";
  }
}

// Maximum size of a Firestore document in bytes (1MB)
const MAX_DOCUMENT_SIZE = 1048576;

export default async function pullNews(): Promise<NewsArticle[]> {
  const startTime = Date.now();
  console.log("[PULL-NEWS] Starting news pull operation");

  try {
    const articles = await fetchArticles();
    await storeArticles(articles);

    const duration = Date.now() - startTime;
    console.log(`[PULL-NEWS] Total operation completed in ${duration}ms`);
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

  return articles;
}

async function storeArticles(articles: NewsArticle[]): Promise<void> {
  const currentDateTime = new Date().toISOString().replace(/[:.]/g, "-");
  console.log(`[PULL-NEWS] Storing ${articles.length} articles in Firestore`);

  // Create a mutable copy of the articles array that we can trim
  let trimmedArticles = [...articles];
  let attemptCount = 0;
  const startTime = Date.now();

  while (trimmedArticles.length > 0) {
    attemptCount++;
    try {
      const document = firestore.doc(`raw-news/${currentDateTime}`);

      const payload = {
        data: trimmedArticles,
        timestamp: new Date(),
        fetchedAt: currentDateTime,
        metadata: {
          originalArticleCount: articles.length,
          storedArticleCount: trimmedArticles.length,
          trimmedArticleCount: articles.length - trimmedArticles.length,
          sourcesBreakdown: getSourcesBreakdown(trimmedArticles),
        },
      };

      // Estimate payload size
      const estimatedSize = estimateDocumentSize(payload);
      console.log(
        `[PULL-NEWS] Attempt ${attemptCount}: Document size estimate ${estimatedSize} bytes with ${trimmedArticles.length} articles`
      );

      if (estimatedSize > MAX_DOCUMENT_SIZE) {
        // Calculate how many articles to remove based on average size
        const avgArticleSize = estimatedSize / trimmedArticles.length;
        const excess = estimatedSize - MAX_DOCUMENT_SIZE;
        const articlesToRemove = Math.ceil(excess / avgArticleSize) + 5; // Add buffer

        // Remove articles from the end of the array
        trimmedArticles = trimmedArticles.slice(
          0,
          trimmedArticles.length - articlesToRemove
        );
        console.log(
          `[PULL-NEWS] Removing ${articlesToRemove} articles. Remaining: ${trimmedArticles.length}`
        );

        // If we removed all articles, fail with an error
        if (trimmedArticles.length === 0) {
          throw new FirestoreError(
            "Unable to store any articles due to size limits"
          );
        }

        continue; // Try again with fewer articles
      }

      // If we reach here, the size should be acceptable
      await document.set(payload);

      const duration = Date.now() - startTime;
      console.log(`[PULL-NEWS] Storage completed in ${duration}ms`);
      console.log(
        `[PULL-NEWS] Stored ${trimmedArticles.length}/${
          articles.length
        } articles (${articles.length - trimmedArticles.length} trimmed)`
      );

      break; // Success - exit the loop
    } catch (error) {
      if (isDocumentSizeError(error)) {
        // If we still get a size error despite our estimate, remove more articles
        const newSize = Math.floor(trimmedArticles.length * 0.8); // Remove 20% more
        console.log(
          `[PULL-NEWS] Size error occurred. Reducing to ${newSize} articles`
        );
        trimmedArticles = trimmedArticles.slice(0, newSize);

        if (trimmedArticles.length === 0) {
          throw new FirestoreError(
            "Unable to store any articles due to size limits"
          );
        }
      } else {
        // For any other error, rethrow
        throw error;
      }
    }
  }
}

/**
 * Estimates the size of an object in bytes when stored in Firestore
 */
function estimateDocumentSize(obj: any): number {
  // Convert to JSON string for a rough size estimate
  const jsonString = JSON.stringify(obj);
  // Each character in JSON is ~1 byte (this is an approximation)
  return jsonString.length;
}

/**
 * Check if an error is related to document size limits
 */
function isDocumentSizeError(error: unknown): boolean {
  return (
    error instanceof Error &&
    error.message.includes("exceeds the maximum allowed size")
  );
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
  } else if (error instanceof FirestoreError) {
    console.error("[PULL-NEWS] Firestore Error:", error.message);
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
