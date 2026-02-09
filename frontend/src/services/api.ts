/** API service for the conversational frontend */
import axios, { AxiosInstance, AxiosRequestConfig, AxiosResponse } from 'axios';
import { config } from '../config';

// Types for the API service
export interface ApiResponse<T = any> {
  success: boolean;
  data?: T;
  error?: {
    code: string;
    message: string;
    details?: any;
  };
}

// Base API service class
class ApiService {
  protected client: AxiosInstance;

  constructor(baseURL: string = config.API_BASE_URL) {
    this.client = axios.create({
      baseURL,
      timeout: config.CHAT_TIMEOUT_MS,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Add request interceptor to include auth token
    this.client.interceptors.request.use(
      (config) => {
        const token = localStorage.getItem('jwt_token');
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
      },
      (error) => {
        return Promise.reject(error);
      }
    );

    // Add response interceptor for error handling
    this.client.interceptors.response.use(
      (response) => response,
      (error) => {
        // Handle token expiration
        if (error.response?.status === 401) {
          localStorage.removeItem('jwt_token');
          window.location.href = '/login';
        }
        return Promise.reject(error);
      }
    );
  }

  /**
   * Make a GET request
   * @param endpoint The API endpoint to call
   * @param config Optional request configuration
   * @returns Promise resolving to the response
   */
  async get<T>(endpoint: string, config?: AxiosRequestConfig): Promise<AxiosResponse<ApiResponse<T>>> {
    return this.client.get<ApiResponse<T>>(endpoint, config);
  }

  /**
   * Make a POST request
   * @param endpoint The API endpoint to call
   * @param data The data to send in the request body
   * @param config Optional request configuration
   * @returns Promise resolving to the response
   */
  async post<T>(endpoint: string, data?: any, config?: AxiosRequestConfig): Promise<AxiosResponse<ApiResponse<T>>> {
    return this.client.post<ApiResponse<T>>(endpoint, data, config);
  }

  /**
   * Make a PUT request
   * @param endpoint The API endpoint to call
   * @param data The data to send in the request body
   * @param config Optional request configuration
   * @returns Promise resolving to the response
   */
  async put<T>(endpoint: string, data?: any, config?: AxiosRequestConfig): Promise<AxiosResponse<ApiResponse<T>>> {
    return this.client.put<ApiResponse<T>>(endpoint, data, config);
  }

  /**
   * Make a DELETE request
   * @param endpoint The API endpoint to call
   * @param config Optional request configuration
   * @returns Promise resolving to the response
   */
  async delete<T>(endpoint: string, config?: AxiosRequestConfig): Promise<AxiosResponse<ApiResponse<T>>> {
    return this.client.delete<ApiResponse<T>>(endpoint, config);
  }
}

export default ApiService;
