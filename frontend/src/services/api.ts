import axios from "axios";

const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1",
  headers: { "Content-Type": "application/json" },
});

// Attach auth token to requests
api.interceptors.request.use((config) => {
  if (typeof window !== "undefined") {
    const token = localStorage.getItem("token");
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
  }
  return config;
});

// Auth
export const register = (data: {
  email: string;
  username: string;
  password: string;
}) => api.post("/auth/register", data);

export const login = (data: { email: string; password: string }) =>
  api.post("/auth/login", data);

// Places
export const getFeed = (params: {
  page?: number;
  page_size?: number;
  category?: string;
  city?: string;
  min_gem_score?: number;
}) => api.get("/places/feed", { params });

export const getPlace = (id: string) => api.get(`/places/${id}`);

export const submitPlace = (data: {
  name: string;
  description?: string;
  category: string;
  latitude?: number;
  longitude?: number;
  city?: string;
  country?: string;
  tags?: string[];
  why_underrated?: string;
  photo_urls?: string[];
}) => api.post("/places/submit", data);

export const getNearby = (data: {
  latitude: number;
  longitude: number;
  radius_km?: number;
  category?: string;
  limit?: number;
}) => api.post("/places/nearby", data);

// Reviews
export const createReview = (data: {
  place_id: string;
  rating: number;
  review_text?: string;
}) => api.post("/reviews/", data);

export const getPlaceReviews = (placeId: string, page?: number) =>
  api.get(`/reviews/place/${placeId}`, { params: { page } });

export const vote = (data: { place_id: string; vote_type: string }) =>
  api.post("/reviews/vote", data);

// Recommendations
export const getRecommendations = (limit?: number) =>
  api.get("/recommendations/for-me", { params: { limit } });

export default api;
