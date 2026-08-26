import axios from 'axios';
import type {
  User, AuthToken, DashboardOverview, CashFlowDataPoint,
  CategorySpendingPoint, MerchantSpendingPoint, AnalyticsFullData,
  Transaction, PaginatedTransactions, Subscription, SubscriptionSummary,
  FinancialGoal, PortfolioSummary, Investment, HealthScore,
  ForecastResponse, AnomalySummary, InsightSummary, Insight,
  CopilotResponse
} from '../types';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

export const apiClient = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Attach JWT token to requests
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('finsight_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Intercept responses for unified error message extraction
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    const errorMsg =
      error.response?.data?.error?.message ||
      error.response?.data?.detail ||
      error.message ||
      'An unexpected error occurred. Please try again.';
    return Promise.reject(new Error(errorMsg));
  }
);

// Auth Services
export const authApi = {
  login: async (email: string, password: string):Promise<AuthToken> => {
    const { data } = await apiClient.post<AuthToken>('/auth/login', { email, password });
    return data;
  },
  register: async (name: string, email: string, password: string): Promise<User> => {
    const { data } = await apiClient.post<User>('/auth/register', { name, email, password });
    return data;
  },
  getMe: async (): Promise<User> => {
    const { data } = await apiClient.get<User>('/auth/me');
    return data;
  }
};

// Transactions Services
export const transactionsApi = {
  list: async (params?: Record<string, any>): Promise<PaginatedTransactions> => {
    const { data } = await apiClient.get<PaginatedTransactions>('/transactions', { params });
    return data;
  },
  create: async (txn: Partial<Transaction>): Promise<Transaction> => {
    const { data } = await apiClient.post<Transaction>('/transactions', txn);
    return data;
  },
  get: async (id: number): Promise<Transaction> => {
    const { data } = await apiClient.get<Transaction>(`/transactions/${id}`);
    return data;
  },
  update: async (id: number, txn: Partial<Transaction>): Promise<Transaction> => {
    const { data } = await apiClient.patch<Transaction>(`/transactions/${id}`, txn);
    return data;
  },
  delete: async (id: number): Promise<void> => {
    await apiClient.delete(`/transactions/${id}`);
  },
  suggestCategory: async (merchant: string, description?: string): Promise<{ category: string; confidence: number }> => {
    const { data } = await apiClient.post('/transactions/suggest-category', { merchant, description });
    return data;
  }
};

// Analytics Services
export const analyticsApi = {
  getOverview: async (): Promise<DashboardOverview> => {
    const { data } = await apiClient.get<DashboardOverview>('/analytics/overview');
    return data;
  },
  getCashFlow: async (period: string = '6m'): Promise<CashFlowDataPoint[]> => {
    const { data } = await apiClient.get<CashFlowDataPoint[]>('/analytics/cash-flow', { params: { period } });
    return data;
  },
  getCategories: async (period: string = 'monthly'): Promise<CategorySpendingPoint[]> => {
    const { data } = await apiClient.get<CategorySpendingPoint[]>('/analytics/categories', { params: { period } });
    return data;
  },
  getMerchants: async (limit: number = 10): Promise<MerchantSpendingPoint[]> => {
    const { data } = await apiClient.get<MerchantSpendingPoint[]>('/analytics/merchants', { params: { limit } });
    return data;
  },
  getFull: async (period: string = 'monthly'): Promise<AnalyticsFullData> => {
    const { data } = await apiClient.get<AnalyticsFullData>('/analytics/full', { params: { period } });
    return data;
  }
};

// Subscriptions Services
export const subscriptionsApi = {
  list: async (status?: string): Promise<Subscription[]> => {
    const { data } = await apiClient.get<Subscription[]>('/subscriptions', { params: { status } });
    return data;
  },
  getSummary: async (): Promise<SubscriptionSummary> => {
    const { data } = await apiClient.get<SubscriptionSummary>('/subscriptions/summary');
    return data;
  },
  create: async (sub: Partial<Subscription>): Promise<Subscription> => {
    const { data } = await apiClient.post<Subscription>('/subscriptions', sub);
    return data;
  },
  update: async (id: number, sub: Partial<Subscription>): Promise<Subscription> => {
    const { data } = await apiClient.patch<Subscription>(`/subscriptions/${id}`, sub);
    return data;
  },
  delete: async (id: number): Promise<void> => {
    await apiClient.delete(`/subscriptions/${id}`);
  }
};

// Goals Services
export const goalsApi = {
  list: async (): Promise<FinancialGoal[]> => {
    const { data } = await apiClient.get<FinancialGoal[]>('/goals');
    return data;
  },
  create: async (goal: Partial<FinancialGoal>): Promise<FinancialGoal> => {
    const { data } = await apiClient.post<FinancialGoal>('/goals', goal);
    return data;
  },
  update: async (id: number, goal: Partial<FinancialGoal>): Promise<FinancialGoal> => {
    const { data } = await apiClient.patch<FinancialGoal>(`/goals/${id}`, goal);
    return data;
  },
  delete: async (id: number): Promise<void> => {
    await apiClient.delete(`/goals/${id}`);
  }
};

// Investments Services
export const investmentsApi = {
  getPortfolio: async (): Promise<PortfolioSummary> => {
    const { data } = await apiClient.get<PortfolioSummary>('/investments');
    return data;
  },
  create: async (inv: Partial<Investment>): Promise<Investment> => {
    const { data } = await apiClient.post<Investment>('/investments', inv);
    return data;
  },
  update: async (id: number, inv: Partial<Investment>): Promise<Investment> => {
    const { data } = await apiClient.patch<Investment>(`/investments/${id}`, inv);
    return data;
  },
  delete: async (id: number): Promise<void> => {
    await apiClient.delete(`/investments/${id}`);
  }
};

// Financial Health Score Services
export const healthScoreApi = {
  getScore: async (): Promise<HealthScore> => {
    const { data } = await apiClient.get<HealthScore>('/health-score');
    return data;
  }
};

// Forecast Services
export const forecastApi = {
  getForecast: async (horizon: number = 3): Promise<ForecastResponse> => {
    const { data } = await apiClient.get<ForecastResponse>('/forecast', { params: { horizon } });
    return data;
  }
};

// Anomalies Services
export const anomaliesApi = {
  getSummary: async (): Promise<AnomalySummary> => {
    const { data } = await apiClient.get<AnomalySummary>('/anomalies');
    return data;
  }
};

// Insights Services
export const insightsApi = {
  getSummary: async (): Promise<InsightSummary> => {
    const { data } = await apiClient.get<InsightSummary>('/insights');
    return data;
  },
  markRead: async (id: number): Promise<Insight> => {
    const { data } = await apiClient.patch<Insight>(`/insights/${id}/read`);
    return data;
  }
};

// Copilot Services
export const copilotApi = {
  query: async (queryText: string): Promise<CopilotResponse> => {
    const { data } = await apiClient.post<CopilotResponse>('/copilot/query', { query: queryText });
    return data;
  }
};
