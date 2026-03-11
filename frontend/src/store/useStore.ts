import { create } from "zustand";

interface Place {
  id: string;
  name: string;
  description?: string;
  category: string;
  city?: string;
  country?: string;
  latitude?: number;
  longitude?: number;
  gem_score: number;
  avg_rating: number;
  review_count: number;
  photo_urls: string[];
  tags: string[];
}

interface User {
  id: string;
  email: string;
  username: string;
  display_name?: string;
  trust_score: number;
}

interface AppState {
  user: User | null;
  token: string | null;
  feedPlaces: Place[];
  selectedPlace: Place | null;
  mapCenter: { lat: number; lng: number };
  mapZoom: number;

  setUser: (user: User | null) => void;
  setToken: (token: string | null) => void;
  setFeedPlaces: (places: Place[]) => void;
  setSelectedPlace: (place: Place | null) => void;
  setMapCenter: (center: { lat: number; lng: number }) => void;
  setMapZoom: (zoom: number) => void;
  logout: () => void;
}

export const useStore = create<AppState>((set) => ({
  user: null,
  token:
    typeof window !== "undefined" ? localStorage.getItem("token") : null,
  feedPlaces: [],
  selectedPlace: null,
  mapCenter: { lat: 37.7749, lng: -122.4194 }, // San Francisco default
  mapZoom: 12,

  setUser: (user) => set({ user }),
  setToken: (token) => {
    if (typeof window !== "undefined") {
      if (token) localStorage.setItem("token", token);
      else localStorage.removeItem("token");
    }
    set({ token });
  },
  setFeedPlaces: (places) => set({ feedPlaces: places }),
  setSelectedPlace: (place) => set({ selectedPlace: place }),
  setMapCenter: (center) => set({ mapCenter: center }),
  setMapZoom: (zoom) => set({ mapZoom: zoom }),
  logout: () => {
    if (typeof window !== "undefined") localStorage.removeItem("token");
    set({ user: null, token: null });
  },
}));
