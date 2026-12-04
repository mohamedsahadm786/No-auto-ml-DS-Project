// Same server in production (/api); the Vite dev server proxies /api to the local backend.
export const API_BASE = import.meta.env.VITE_API_URL ?? "/api";
