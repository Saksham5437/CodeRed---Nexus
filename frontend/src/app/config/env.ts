export interface AppEnvConfig {
  readonly apiBaseUrl: string;
  readonly appName: string;
  readonly appEnv: string;
  readonly enableRouteGuards: boolean;
}

export const env: AppEnvConfig = {
  apiBaseUrl: import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000/api/v1',
  appName: import.meta.env.VITE_APP_NAME ?? 'Intelligent Knowledge Graph',
  appEnv: import.meta.env.VITE_APP_ENV ?? 'development',
  enableRouteGuards: import.meta.env.VITE_ENABLE_ROUTE_GUARDS === 'true',
};
