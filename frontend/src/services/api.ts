import axios from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_BACKEND_URL || 'http://localhost:8000/api/v1',
  timeout: 30000, // 30 seconds timeout for video processing
});

export interface UploadResponse {
  video_id: string;
  path: string;
  filename: string;
  size: number;
}

export interface ProcessResponse {
  video_id: string;
  task_id: string;
  status: string;
  message: string;
}

export interface TaskStatusResponse {
  task_id: string;
  status: string;
  progress?: number;
  message?: string;
  result?: {
    video_id: string;
    start_second: number;
    total_score: number;
    duration: number;
    scores: number[];
  };
  error?: string;
}

export interface CutResponse {
  video_id: string;
  clip_url: string;
  start_second: number;
  duration: number;
  file_size: number;
}

export const uploadVideo = async (file: File): Promise<UploadResponse> => {
  const formData = new FormData();
  formData.append('file', file);
  
  const response = await api.post<UploadResponse>('/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  
  return response.data;
};

export const processVideo = async (videoId: string): Promise<ProcessResponse> => {
  const response = await api.post<ProcessResponse>(`/process/${videoId}`);
  return response.data;
};

export const cutVideo = async (videoId: string, startSecond: number): Promise<ProcessResponse> => {
  const response = await api.post<ProcessResponse>(`/cut/${videoId}?start_second=${startSecond}`);
  return response.data;
};

export const getTaskStatus = async (taskId: string): Promise<TaskStatusResponse> => {
  const response = await api.get<TaskStatusResponse>(`/status/${taskId}`);
  return response.data;
};

export const downloadClip = (clipUrl: string): string => {
  const baseURL = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8000/api/v1';
  return `${baseURL}${clipUrl}`;
};
