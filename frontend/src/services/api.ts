import axios from 'axios';

// Set to true to connect to the FastAPI backend via Vite proxy
// Set to false to use built-in mock data (guaranteed to work, no backend needed)
export const hasBackend = false;

export const apiClient = axios.create({
  baseURL: '/api',
  timeout: 15000,
});

export async function delay<T>(value: T, ms = 350): Promise<T> {
  await new Promise((resolve) => window.setTimeout(resolve, ms));
  return value;
}
