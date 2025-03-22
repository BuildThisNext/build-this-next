import { exec } from "child_process";
import { promisify } from "util";
import fs from "fs/promises";
import path from "path";
import os from "os";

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
