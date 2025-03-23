import { exec } from "child_process";
import { promisify } from "util";
import fs from "fs/promises";
import path from "path";
import os from "os";
import { firestore } from "../config/firebase.config";

const execAsync = promisify(exec);

async function getAccessToken(): Promise<string> {
  const { stdout } = await execAsync("gcloud auth print-access-token");
  return stdout.trim();
}

export async function generateProjectIdea(prompt: string): Promise<string> {
  const request = {
    contents: [
      {
        role: "user",
        parts: [
          {
            text: prompt,
          },
        ],
      },
    ],
    generationConfig: {
      responseModalities: ["TEXT"],
      temperature: 1,
      maxOutputTokens: 8192,
      topP: 0.95,
    },
    safetySettings: [
      {
        category: "HARM_CATEGORY_HATE_SPEECH",
        threshold: "OFF",
      },
      {
        category: "HARM_CATEGORY_DANGEROUS_CONTENT",
        threshold: "OFF",
      },
      {
        category: "HARM_CATEGORY_SEXUALLY_EXPLICIT",
        threshold: "OFF",
      },
      {
        category: "HARM_CATEGORY_HARASSMENT",
        threshold: "OFF",
      },
    ],
  };

  // Create temp file with unique name
  const tempFile = path.join(os.tmpdir(), `vertex-request-${Date.now()}.json`);

  try {
    await fs.writeFile(tempFile, JSON.stringify(request, null, 2));

    const projectId = process.env.VERTEX_PROJECT_ID || "buildthisnext";
    const location = process.env.VERTEX_LOCATION || "us-central1";
    const modelId = process.env.VERTEX_MODEL_ID || "gemini-2.0-flash-001";
    const apiEndpoint = `${location}-aiplatform.googleapis.com`;

    // Get the access token programmatically
    const accessToken = await getAccessToken();

    const { stdout, stderr } = await execAsync(`curl -X POST \
      -H "Content-Type: application/json" \
      -H "Authorization: Bearer ${accessToken}" \
      -s \
      "https://${apiEndpoint}/v1/projects/${projectId}/locations/${location}/publishers/google/models/${modelId}:generateContent" \
      -d @"${tempFile}"`);

    if (stderr) {
      console.error("Curl stderr:", stderr);
    }

    if (!stdout) {
      throw new Error("Empty response from Vertex AI");
    }

    try {
      const response = JSON.parse(stdout);
      if (!response) {
        throw new Error("Invalid response format");
      }

      // For debugging
      console.log(
        "Vertex AI response structure:",
        JSON.stringify(response, null, 2).substring(0, 500) + "..."
      );

      if (
        response.candidates &&
        response.candidates[0] &&
        response.candidates[0].content &&
        response.candidates[0].content.parts &&
        response.candidates[0].content.parts[0] &&
        response.candidates[0].content.parts[0].text
      ) {
        return response.candidates[0].content.parts[0].text;
      }

      return stdout; // Return raw response if structure is unexpected
    } catch (error) {
      console.error("Failed to parse Vertex AI response:", error);
      throw new Error("Invalid response from Vertex AI");
    }
  } catch (error) {
    console.error("Vertex AI generation error:", error);
    if (error instanceof Error) {
      throw error;
    }
    throw new Error("Failed to generate project idea");
  } finally {
    // Clean up temp file
    try {
      await fs.unlink(tempFile);
    } catch (error) {
      console.error("Failed to clean up temp file:", error);
    }
  }
}

/**
 * Process news articles to extract problem spaces
 */
export async function processNewsArticles(
  articles: any[]
): Promise<{ problemSpaces: any[] }> {
  const prompt = `
    You are an AI specialized in identifying technological and business problem spaces from news articles.
    
    Instructions:
    1. Analyze the provided batch of news articles
    2. Identify emerging problem spaces, challenges, or opportunities that could be addressed with technology
    3. For each problem space, provide:
       - A clear title
       - A concise description
       - The source articles that informed this insight (by index)
       - Potential areas for innovation
    
    Format your response as a structured JSON object following this exact schema:
    {
      "problemSpaces": [
        {
          "title": "Problem space title",
          "description": "Concise description of the problem space",
          "sourceArticleIndices": [0, 2, 5],
          "potentialAreas": ["Area 1", "Area 2"]
        }
      ]
    }
    
    Articles: ${JSON.stringify(articles.slice(0, 25))}
  `;

  const request = {
    contents: [
      {
        role: "user",
        parts: [
          {
            text: prompt,
          },
        ],
      },
    ],
    generationConfig: {
      responseModalities: ["TEXT"],
      temperature: 0.2, // Lower temperature for more consistent outputs
      maxOutputTokens: 8192,
      topP: 0.95,
    },
    tools: [
      {
        functionDeclarations: [
          {
            name: "extractProblemSpaces",
            description: "Extract problem spaces from news articles",
            parameters: {
              type: "OBJECT",
              properties: {
                problemSpaces: {
                  type: "ARRAY",
                  description: "Array of identified problem spaces",
                  items: {
                    type: "OBJECT",
                    properties: {
                      title: {
                        type: "STRING",
                        description: "Title of the problem space",
                      },
                      description: {
                        type: "STRING",
                        description: "Description of the problem space",
                      },
                      sourceArticleIndices: {
                        type: "ARRAY",
                        description:
                          "Indices of source articles that informed this problem space",
                        items: {
                          type: "INTEGER",
                        },
                      },
                      potentialAreas: {
                        type: "ARRAY",
                        description: "Potential areas for innovation",
                        items: {
                          type: "STRING",
                        },
                      },
                    },
                    required: [
                      "title",
                      "description",
                      "sourceArticleIndices",
                      "potentialAreas",
                    ],
                  },
                },
              },
              required: ["problemSpaces"],
            },
          },
        ],
      },
    ],
    safetySettings: [
      {
        category: "HARM_CATEGORY_HATE_SPEECH",
        threshold: "OFF",
      },
      {
        category: "HARM_CATEGORY_DANGEROUS_CONTENT",
        threshold: "OFF",
      },
      {
        category: "HARM_CATEGORY_SEXUALLY_EXPLICIT",
        threshold: "OFF",
      },
      {
        category: "HARM_CATEGORY_HARASSMENT",
        threshold: "OFF",
      },
    ],
  };

  // Create temp file with unique name
  const tempFile = path.join(os.tmpdir(), `vertex-request-${Date.now()}.json`);

  try {
    await fs.writeFile(tempFile, JSON.stringify(request, null, 2));

    const projectId = process.env.VERTEX_PROJECT_ID || "buildthisnext";
    const location = process.env.VERTEX_LOCATION || "us-central1";
    const modelId = process.env.VERTEX_MODEL_ID || "gemini-2.0-flash-001";
    const apiEndpoint = `${location}-aiplatform.googleapis.com`;

    // Get the access token programmatically
    const accessToken = await getAccessToken();

    const { stdout, stderr } = await execAsync(`curl -X POST \
      -H "Content-Type: application/json" \
      -H "Authorization: Bearer ${accessToken}" \
      -s \
      "https://${apiEndpoint}/v1/projects/${projectId}/locations/${location}/publishers/google/models/${modelId}:generateContent" \
      -d @"${tempFile}"`);

    if (stderr) {
      console.error("Curl stderr:", stderr);
    }

    if (!stdout) {
      throw new Error("Empty response from Vertex AI");
    }

    try {
      const response = JSON.parse(stdout);

      console.log("Processing response from Vertex AI");

      // Check for function call
      if (
        response.candidates &&
        response.candidates[0] &&
        response.candidates[0].content &&
        response.candidates[0].content.parts &&
        response.candidates[0].content.parts[0] &&
        response.candidates[0].content.parts[0].functionCall
      ) {
        const functionCall =
          response.candidates[0].content.parts[0].functionCall;
        if (functionCall.name === "extractProblemSpaces") {
          return functionCall.args;
        }
      }

      // Fallback: try to extract JSON from text response
      if (
        response.candidates &&
        response.candidates[0] &&
        response.candidates[0].content &&
        response.candidates[0].content.parts &&
        response.candidates[0].content.parts[0] &&
        response.candidates[0].content.parts[0].text
      ) {
        // Try to extract JSON from text response
        const text = response.candidates[0].content.parts[0].text;
        const jsonMatch =
          text.match(/```json\n([\s\S]*?)\n```/) || text.match(/\{[\s\S]*\}/);

        if (jsonMatch) {
          return JSON.parse(jsonMatch[0]);
        }

        // If no JSON format found, return default structure
        return { problemSpaces: [] };
      }

      throw new Error("Could not parse response from Vertex AI");
    } catch (error) {
      console.error("Failed to parse Vertex AI response:", error);
      throw new Error("Invalid response from Vertex AI");
    }
  } catch (error) {
    console.error("Vertex AI processing error:", error);
    if (error instanceof Error) {
      throw error;
    }
    throw new Error("Failed to process news articles");
  } finally {
    // Clean up temp file
    try {
      await fs.unlink(tempFile);
    } catch (error) {
      console.error("Failed to clean up temp file:", error);
    }
  }
}

/**
 * Process news articles to extract problem spaces and store them via function calling
 */
export async function processNewsArticlesWithFunctionCalling(
  articles: any[]
): Promise<boolean> {
  const prompt = `
    You are an AI specialized in identifying technological and business problem spaces from news articles.
    
    Instructions:
    1. Analyze the provided batch of news articles
    2. Identify emerging problem spaces, challenges, or opportunities that could be addressed with technology
    3. For each problem space, provide:
       - A clear title
       - A concise description
       - The source articles that informed this insight (by index)
       - Potential areas for innovation
    
    Call the storeProblemSpaces function with the extracted problem spaces.
    
    Articles: ${JSON.stringify(articles.slice(0, 25))}
  `;

  const currentDateTime = new Date().toISOString().replace(/[:.]/g, "-");

  const request = {
    contents: [
      {
        role: "user",
        parts: [
          {
            text: prompt,
          },
        ],
      },
    ],
    generationConfig: {
      responseModalities: ["TEXT"],
      temperature: 0.2,
      maxOutputTokens: 8192,
      topP: 0.95,
    },
    tools: [
      {
        functionDeclarations: [
          {
            name: "storeProblemSpaces",
            description: "Store extracted problem spaces to Firestore",
            parameters: {
              type: "OBJECT",
              properties: {
                problemSpaces: {
                  type: "ARRAY",
                  description: "Array of identified problem spaces",
                  items: {
                    type: "OBJECT",
                    properties: {
                      title: {
                        type: "STRING",
                        description: "Title of the problem space",
                      },
                      description: {
                        type: "STRING",
                        description: "Description of the problem space",
                      },
                      sourceArticleIndices: {
                        type: "ARRAY",
                        description:
                          "Indices of source articles that informed this problem space",
                        items: {
                          type: "INTEGER",
                        },
                      },
                      potentialAreas: {
                        type: "ARRAY",
                        description: "Potential areas for innovation",
                        items: {
                          type: "STRING",
                        },
                      },
                    },
                    required: [
                      "title",
                      "description",
                      "sourceArticleIndices",
                      "potentialAreas",
                    ],
                  },
                },
                batchId: {
                  type: "STRING",
                  description: "Batch ID for this processing run",
                },
              },
              required: ["problemSpaces", "batchId"],
            },
          },
        ],
      },
    ],
    safetySettings: [
      {
        category: "HARM_CATEGORY_HATE_SPEECH",
        threshold: "OFF",
      },
      {
        category: "HARM_CATEGORY_DANGEROUS_CONTENT",
        threshold: "OFF",
      },
      {
        category: "HARM_CATEGORY_SEXUALLY_EXPLICIT",
        threshold: "OFF",
      },
      {
        category: "HARM_CATEGORY_HARASSMENT",
        threshold: "OFF",
      },
    ],
  };

  // Create temp file with unique name
  const tempFile = path.join(os.tmpdir(), `vertex-request-${Date.now()}.json`);

  try {
    await fs.writeFile(tempFile, JSON.stringify(request, null, 2));

    const projectId = process.env.VERTEX_PROJECT_ID || "buildthisnext";
    const location = process.env.VERTEX_LOCATION || "us-central1";
    const modelId = process.env.VERTEX_MODEL_ID || "gemini-2.0-flash-001";
    const apiEndpoint = `${location}-aiplatform.googleapis.com`;

    // Get the access token programmatically
    const accessToken = await getAccessToken();

    const { stdout, stderr } = await execAsync(`curl -X POST \
      -H "Content-Type: application/json" \
      -H "Authorization: Bearer ${accessToken}" \
      -s \
      "https://${apiEndpoint}/v1/projects/${projectId}/locations/${location}/publishers/google/models/${modelId}:generateContent" \
      -d @"${tempFile}"`);

    if (stderr) {
      console.error("Curl stderr:", stderr);
    }

    if (!stdout) {
      throw new Error("Empty response from Vertex AI");
    }

    try {
      const response = JSON.parse(stdout);

      // Log full response for debugging
      console.log(
        "Vertex AI full response:",
        JSON.stringify(response, null, 2)
      );
      console.log("Processing response from Vertex AI");

      // Extract problem spaces from the response in various formats
      const problemSpaces = extractProblemSpacesFromResponse(
        response,
        currentDateTime
      );

      if (problemSpaces) {
        // Store the problem spaces in Firestore
        await storeExtractedProblemSpaces(
          {
            problemSpaces: problemSpaces,
            batchId: currentDateTime,
          },
          articles
        );
        return true;
      }

      throw new Error("Could not extract problem spaces from response");
    } catch (error) {
      console.error("Failed to parse Vertex AI response:", error);
      throw new Error("Invalid response from Vertex AI");
    }
  } catch (error) {
    console.error("Vertex AI processing error:", error);
    if (error instanceof Error) {
      throw error;
    }
    throw new Error("Failed to process news articles");
  } finally {
    // Clean up temp file
    try {
      await fs.unlink(tempFile);
    } catch (error) {
      console.error("Failed to clean up temp file:", error);
    }
  }
}

/**
 * Extract problem spaces from the Vertex AI response in various formats
 */
function extractProblemSpacesFromResponse(
  response: any,
  currentDateTime: string
): any[] | null {
  // First, try to get problem spaces from function call
  if (
    response.candidates &&
    response.candidates[0] &&
    response.candidates[0].content &&
    response.candidates[0].content.parts &&
    response.candidates[0].content.parts[0] &&
    response.candidates[0].content.parts[0].functionCall
  ) {
    const functionCall = response.candidates[0].content.parts[0].functionCall;
    if (
      functionCall.name === "storeProblemSpaces" &&
      functionCall.args &&
      functionCall.args.problemSpaces
    ) {
      return functionCall.args.problemSpaces;
    }
  }

  // Second, try to extract problem spaces from text response
  if (
    response.candidates &&
    response.candidates[0] &&
    response.candidates[0].content &&
    response.candidates[0].content.parts &&
    response.candidates[0].content.parts[0] &&
    response.candidates[0].content.parts[0].text
  ) {
    const text = response.candidates[0].content.parts[0].text;

    // Try to find a JSON block in the text
    try {
      // Try markdown code block format
      const jsonBlockMatch = text.match(/```(?:json)?\n([\s\S]*?)\n```/);
      if (jsonBlockMatch && jsonBlockMatch[1]) {
        const parsed = JSON.parse(jsonBlockMatch[1]);
        if (parsed.problemSpaces) {
          return parsed.problemSpaces;
        }
      }

      // Try to find any JSON object in the text
      const jsonMatch = text.match(/(\{[\s\S]*\})/);
      if (jsonMatch && jsonMatch[1]) {
        const parsed = JSON.parse(jsonMatch[1]);
        if (parsed.problemSpaces) {
          return parsed.problemSpaces;
        }
      }

      // If we found text but no proper JSON, try to parse the whole text as JSON
      try {
        const parsed = JSON.parse(text);
        if (parsed.problemSpaces) {
          return parsed.problemSpaces;
        }
      } catch (e) {
        // Not valid JSON, continue to other methods
      }

      // As a last resort, use regex to extract what seems like problem spaces
      console.log("Using regex to extract problem spaces from text");
      const extractedSpaces = extractProblemSpacesWithRegex(text);
      if (extractedSpaces && extractedSpaces.length > 0) {
        return extractedSpaces;
      }
    } catch (error) {
      console.error("Error extracting JSON from text:", error);
    }
  }

  return null;
}

/**
 * Attempt to extract problem spaces using regex patterns from unstructured text
 */
function extractProblemSpacesWithRegex(text: string): any[] {
  const problemSpaces = [];

  // Look for title-like patterns followed by descriptions
  const titlePattern =
    /(?:Problem|Challenge|Opportunity)\s*(?:\d+|Space)?\s*[:-]\s*([^\n]+)/gi;
  let match;

  while ((match = titlePattern.exec(text)) !== null) {
    const title = match[1].trim();
    const startIndex = match.index + match[0].length;

    // Try to find the end of this section (next title or end of text)
    const nextTitleMatch = titlePattern.exec(text);
    const endIndex = nextTitleMatch ? nextTitleMatch.index : text.length;

    // Reset regex to continue from current position in next iteration
    titlePattern.lastIndex = match.index + 1;

    // Extract the description section
    const sectionText = text.substring(startIndex, endIndex).trim();

    // Try to find source articles mentioned
    const sourceIndicesMatch = sectionText.match(
      /Source(?:s)?\s*(?:Article(?:s)?)?(?:\s*Indic(?:es|e))?\s*:?\s*\[?([0-9,\s]+)\]?/i
    );
    const sourceArticleIndices = sourceIndicesMatch
      ? sourceIndicesMatch[1]
          .split(/\s*,\s*/)
          .map((num) => parseInt(num.trim(), 10))
      : [];

    // Try to find potential areas
    const potentialAreasText = sectionText.match(
      /Potential\s*Areas\s*:?\s*([\s\S]+?)(?:\n\n|\n[A-Z]|$)/i
    );
    const potentialAreas = potentialAreasText
      ? potentialAreasText[1]
          .split(/\n-|\n•|\n\*|\n\d+\./)
          .filter(Boolean)
          .map((area) => area.trim())
      : [];

    // Get description by removing known parts
    let description = sectionText;
    if (sourceIndicesMatch) {
      description = description.replace(sourceIndicesMatch[0], "");
    }
    if (potentialAreasText) {
      description = description.replace(potentialAreasText[0], "");
    }
    description = description.trim();

    problemSpaces.push({
      title,
      description,
      sourceArticleIndices:
        sourceArticleIndices.length > 0 ? sourceArticleIndices : [0, 1], // Default to first articles if none found
      potentialAreas:
        potentialAreas.length > 0
          ? potentialAreas
          : ["Technology Solutions", "Innovation"],
    });
  }

  return problemSpaces;
}

/**
 * Store problem spaces extracted by the LLM into Firestore
 */
async function storeExtractedProblemSpaces(
  args: { problemSpaces: any[]; batchId: string },
  sourceArticles: any[]
): Promise<void> {
  const { problemSpaces, batchId } = args;

  if (!problemSpaces || problemSpaces.length === 0) {
    console.log("[VERTEX-AI] No problem spaces to store");
    return;
  }

  console.log(
    `[VERTEX-AI] Storing ${problemSpaces.length} problem spaces in Firestore with batch ID ${batchId}`
  );

  const document = firestore.doc(`problem-spaces/${batchId}`);
  const startTime = Date.now();

  // Enhance problem spaces with full article data for reference
  const enhancedProblemSpaces = problemSpaces.map((ps) => {
    // Add full article data for each referenced source
    const fullSourceArticles = (ps.sourceArticleIndices || [])
      .map((index: number) => sourceArticles[index])
      .filter(Boolean);

    return {
      ...ps,
      sourceArticles: fullSourceArticles,
      createdAt: new Date(),
      batchId: batchId,
    };
  });

  await document.set({
    problemSpaces: enhancedProblemSpaces,
    timestamp: new Date(),
    generatedAt: batchId,
    metadata: {
      problemSpacesCount: enhancedProblemSpaces.length,
      sourceArticlesCount: sourceArticles.length,
    },
  });

  const duration = Date.now() - startTime;
  console.log(`[VERTEX-AI] Problem spaces storage completed in ${duration}ms`);
}
