import { env } from '@/app/config/env';
import { useAuthStore } from '@/store/authStore';
import { ApiClientError, type ApiErrorPayload } from '@/types/api';

export interface RequestOptions extends Omit<RequestInit, 'body'> {
  body?: unknown;
  query?: Record<string, string | number | boolean | undefined>;
  skipAuthRefresh?: boolean;
}

const CSRF_COOKIE_NAME = 'kg_csrf_token';
const CSRF_HEADER_NAME = 'X-CSRF-Token';

export function readCookie(name: string): string | null {
  if (typeof document === 'undefined') {
    return null;
  }
  const cookies = document.cookie ? document.cookie.split('; ') : [];
  for (const cookie of cookies) {
    const eqIndex = cookie.indexOf('=');
    if (eqIndex === -1) {
      continue;
    }
    const key = decodeURIComponent(cookie.slice(0, eqIndex));
    if (key === name) {
      return decodeURIComponent(cookie.slice(eqIndex + 1));
    }
  }
  return null;
}

function buildUrl(path: string, query?: RequestOptions['query']): string {
  const normalizedBase = env.apiBaseUrl.replace(/\/+$/, '');
  const normalizedPath = path.startsWith('/') ? path : `/${path}`;
  const url = new URL(`${normalizedBase}${normalizedPath}`);

  if (query) {
    for (const [key, value] of Object.entries(query)) {
      if (value !== undefined) {
        url.searchParams.set(key, String(value));
      }
    }
  }

  return url.toString();
}

let inFlightRefresh: Promise<string | null> | null = null;

async function attemptSilentRefresh(): Promise<string | null> {
  if (inFlightRefresh) {
    return inFlightRefresh;
  }

  inFlightRefresh = (async () => {
    try {
      const csrf = readCookie(CSRF_COOKIE_NAME);
      const headers = new Headers();
      if (csrf) {
        headers.set(CSRF_HEADER_NAME, csrf);
      }

      const response = await fetch(buildUrl('/auth/refresh'), {
        method: 'POST',
        credentials: 'include',
        headers,
      });

      if (!response.ok) {
        useAuthStore.getState().clearSession();
        return null;
      }

      const data = (await response.json()) as {
        access_token: string;
        user: {
          id: string;
          email: string;
          full_name: string;
          role: 'user' | 'admin';
          is_active: boolean;
          is_verified: boolean;
        };
      };

      useAuthStore.getState().setSession(
        {
          id: data.user.id,
          email: data.user.email,
          fullName: data.user.full_name,
          role: data.user.role,
          isActive: data.user.is_active,
          isVerified: data.user.is_verified,
        },
        data.access_token,
      );
      return data.access_token;
    } catch {
      useAuthStore.getState().clearSession();
      return null;
    } finally {
      inFlightRefresh = null;
    }
  })();

  return inFlightRefresh;
}

async function request<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const { body, query, headers, skipAuthRefresh = false, ...rest } = options;
  const method = (rest.method ?? 'GET').toUpperCase();
  const token = useAuthStore.getState().accessToken;

  const requestHeaders = new Headers(headers);
  if (!requestHeaders.has('Content-Type') && body !== undefined && !(body instanceof FormData)) {
    requestHeaders.set('Content-Type', 'application/json');
  }
  if (token) {
    requestHeaders.set('Authorization', `Bearer ${token}`);
  }
  if (method !== 'GET' && method !== 'HEAD') {
    const csrf = readCookie(CSRF_COOKIE_NAME);
    if (csrf && !requestHeaders.has(CSRF_HEADER_NAME)) {
      requestHeaders.set(CSRF_HEADER_NAME, csrf);
    }
  }

  const response = await fetch(buildUrl(path, query), {
    ...rest,
    method,
    credentials: 'include',
    headers: requestHeaders,
    body: body instanceof FormData ? body : body !== undefined ? JSON.stringify(body) : undefined,
  });

  if (
    response.status === 401 &&
    !skipAuthRefresh &&
    !path.startsWith('/auth/login') &&
    !path.startsWith('/auth/refresh') &&
    !path.startsWith('/auth/register') &&
    readCookie(CSRF_COOKIE_NAME)
  ) {
    const refreshedToken = await attemptSilentRefresh();
    if (refreshedToken) {
      return request<T>(path, { ...options, skipAuthRefresh: true });
    }
  }

  if (!response.ok) {
    let payload: ApiErrorPayload = {
      code: 'HTTP_ERROR',
      message: response.statusText || 'Request failed',
    };

    try {
      const parsed = (await response.json()) as Partial<ApiErrorPayload>;
      if (parsed.message || parsed.code) {
        payload = {
          code: parsed.code ?? 'HTTP_ERROR',
          message: parsed.message ?? payload.message,
          details: parsed.details,
        };
      }
    } catch {
      // Preserve fallback error payload when body is not JSON
    }

    throw new ApiClientError(response.status, payload);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return (await response.json()) as T;
}

export const apiClient = {
  get: <T>(path: string, options?: RequestOptions) =>
    request<T>(path, { ...options, method: 'GET' }),
  post: <T>(path: string, body?: unknown, options?: RequestOptions) =>
    request<T>(path, { ...options, method: 'POST', body }),
  put: <T>(path: string, body?: unknown, options?: RequestOptions) =>
    request<T>(path, { ...options, method: 'PUT', body }),
  patch: <T>(path: string, body?: unknown, options?: RequestOptions) =>
    request<T>(path, { ...options, method: 'PATCH', body }),
  delete: <T>(path: string, options?: RequestOptions) =>
    request<T>(path, { ...options, method: 'DELETE' }),
};
