import axios, { AxiosInstance, AxiosResponse, AxiosError } from 'axios';
import { config } from '../config';
import {
  ProblemSpacesRequest,
  ProblemSpacesResponse,
  ClaimProblemSpaceResponse,
  DeveloperProfile,
  SearchFilters,
  Pagination,
  UserProblemSpaceSubmission,
  UserSubmissionResponse,
  FeedbackRequest,
  FeedbackResponse,
} from '../types/api';

interface ApiErrorResponse {
  detail?: string;
  message?: string;
  [key: string]: unknown;
}

export class ApiError extends Error {
  constructor(
    message: string,
    public status?: number,
    public response?: ApiErrorResponse
  ) {
    super(message);
    this.name = 'ApiError';
  }
}

class ApiService {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: config.api.baseUrl,
      timeout: config.api.timeout,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    this.client.interceptors.request.use(
      (config) => {
        console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`);
        return config;
      },
      (error: AxiosError) => {
        console.error('API Request Error:', error);
        return Promise.reject(new Error(error.message || 'Request failed'));
      }
    );

    this.client.interceptors.response.use(
      (response: AxiosResponse) => {
        console.log(`API Response: ${response.status} ${response.config.url}`);
        return response;
      },
      (error: AxiosError) => {
        console.error('API Response Error:', error);
        
        if (error.response) {
          const responseData = error.response.data as ApiErrorResponse;
          const message = responseData?.detail || responseData?.message || 'Server error';
          throw new ApiError(message, error.response.status, responseData);
        } else if (error.request) {
          throw new ApiError('Network error - unable to reach the server', 0);
        } else {
          throw new ApiError(error.message || 'Unknown error', 0);
        }
      }
    );
  }

  async getProblemSpaces(
    developerProfile: DeveloperProfile,
    searchFilters?: SearchFilters,
    pagination?: Pagination
  ): Promise<ProblemSpacesResponse> {
    const request: ProblemSpacesRequest = {
      developer_profile: developerProfile,
      search_filters: searchFilters,
      pagination: pagination || { 
        page: config.defaults.pagination.page, 
        limit: config.defaults.pagination.limit 
      },
    };

    try {
      const response = await this.client.post<ProblemSpacesResponse>(
        config.api.endpoints.problemSpaces,
        request
      );
      return response.data;
    } catch (error) {
      if (error instanceof ApiError) {
        throw error;
      }
      const errorMessage = error instanceof Error ? error.message : 'Failed to fetch problem spaces';
      throw new ApiError(errorMessage, 0);
    }
  }

  async claimProblemSpace(problemSpaceId: string): Promise<ClaimProblemSpaceResponse> {
    try {
      const response = await this.client.post<ClaimProblemSpaceResponse>(
        `${config.api.endpoints.claimProblemSpace}?problem_space_id=${encodeURIComponent(problemSpaceId)}`
      );
      return response.data;
    } catch (error) {
      if (error instanceof ApiError) {
        throw error;
      }
      const errorMessage = error instanceof Error ? error.message : 'Failed to claim problem space';
      throw new ApiError(errorMessage, 0);
    }
  }

  async submitUserProblemSpace(submission: UserProblemSpaceSubmission): Promise<UserSubmissionResponse> {
    try {
      const response = await this.client.post<UserSubmissionResponse>(
        config.api.endpoints.userSubmission,
        submission
      );
      return response.data;
    } catch (error) {
      if (error instanceof ApiError) {
        throw error;
      }
      const errorMessage = error instanceof Error ? error.message : 'Failed to submit problem space';
      throw new ApiError(errorMessage, 0);
    }
  }

  async submitFeedback(feedback: FeedbackRequest): Promise<FeedbackResponse> {
    try {
      const response = await this.client.post<FeedbackResponse>(
        config.api.endpoints.feedback,
        feedback
      );
      return response.data;
    } catch (error) {
      if (error instanceof ApiError) {
        throw error;
      }
      const errorMessage = error instanceof Error ? error.message : 'Failed to submit feedback';
      throw new ApiError(errorMessage, 0);
    }
  }
}

export const apiService = new ApiService();
