export interface User {
  id: number;
  email: string;
  name: string;
  role: string;
  created_at: string;
  updated_at: string;
}

export interface AuthToken {
  access_token: string;
  token_type: string;
  user_id: number;
  name: string;
  email: string;
  role: string;
}

export interface KPICardData {
  label: string;
  current_value: number;
  previous_value: number;
  change_percentage: number;
  trend: 'UP' | 'DOWN' | 'FLAT';
  is_positive: boolean;
}

export interface DashboardOverview {
  current_balance: KPICardData;
  monthly_income: KPICardData;
  monthly_expenses: KPICardData;
  savings_rate: KPICardData;
}

export interface CashFlowDataPoint {
  date: string;
  label: string;
  income: number;
  expenses: number;
  net_savings: number;
}

export interface CategorySpendingPoint {
  category: string;
  amount: number;
  percentage: number;
  transaction_count: number;
}

export interface MerchantSpendingPoint {
  merchant: string;
  category: string;
  amount: number;
  transaction_count: number;
}

export interface CategoryGrowthPoint {
  category: string;
  current_period: number;
  previous_period: number;
  growth_rate: number;
}

export interface AnalyticsFullData {
  period: string;
  overview: DashboardOverview;
  cash_flow: CashFlowDataPoint[];
  categories: CategorySpendingPoint[];
  top_merchants: MerchantSpendingPoint[];
  category_growth: CategoryGrowthPoint[];
  average_transaction_size: number;
  recurring_vs_discretionary: {
    recurring: number;
    discretionary: number;
  };
}

export interface Transaction {
  id: number;
  user_id: number;
  date: string;
  description: string;
  merchant: string;
  amount: number;
  type: 'INCOME' | 'EXPENSE';
  category: string;
  payment_method: string;
  notes?: string;
  created_at: string;
  updated_at: string;
}

export interface PaginatedTransactions {
  items: Transaction[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface Subscription {
  id: number;
  user_id: number;
  merchant: string;
  amount: number;
  billing_cycle: 'MONTHLY' | 'YEARLY' | 'WEEKLY';
  next_billing_date: string;
  category: string;
  status: 'ACTIVE' | 'PAUSED' | 'CANCELLED';
  created_at: string;
  updated_at: string;
}

export interface DuplicateAlert {
  merchant: string;
  subscription_ids: number[];
  amounts: number[];
  message: string;
}

export interface SubscriptionSummary {
  total_monthly_cost: number;
  total_yearly_cost: number;
  active_count: number;
  paused_count: number;
  upcoming_payments: Subscription[];
  potential_duplicates: DuplicateAlert[];
}

export interface FinancialGoal {
  id: number;
  user_id: number;
  name: string;
  target_amount: number;
  current_amount: number;
  target_date: string;
  category: string;
  progress_percentage: number;
  remaining_amount: number;
  days_remaining: number;
  required_monthly_contribution: number;
  status: 'ON_TRACK' | 'BEHIND' | 'COMPLETED' | 'EXPIRED';
  created_at: string;
  updated_at: string;
}

export interface Investment {
  id: number;
  user_id: number;
  asset_name: string;
  symbol: string;
  asset_type: 'STOCK' | 'ETF' | 'MUTUAL_FUND' | 'CRYPTO' | 'OTHER';
  quantity: number;
  average_buy_price: number;
  current_price: number;
  invested_value: number;
  current_value: number;
  profit_loss: number;
  return_percentage: number;
  created_at: string;
  updated_at: string;
}

export interface AssetAllocationPoint {
  asset_type: string;
  total_invested: number;
  total_current_value: number;
  percentage: number;
}

export interface PortfolioSummary {
  total_invested_value: number;
  total_current_value: number;
  total_profit_loss: number;
  total_return_percentage: number;
  holdings_count: number;
  asset_allocation: AssetAllocationPoint[];
  holdings: Investment[];
  disclaimer: string;
}

export interface ComponentScore {
  name: string;
  key: string;
  score: number;
  weight: number;
  weighted_score: number;
  rating: 'EXCELLENT' | 'GOOD' | 'FAIR' | 'POOR';
  explanation: string;
}

export interface HealthRecommendation {
  title: string;
  impact: 'HIGH' | 'MEDIUM' | 'LOW';
  action: string;
}

export interface HealthScore {
  overall_score: number;
  rating: 'EXCELLENT' | 'GOOD' | 'FAIR' | 'POOR';
  components: ComponentScore[];
  recommendations: HealthRecommendation[];
  summary: string;
  disclaimer: string;
}

export interface ForecastPoint {
  month_label: string;
  date: string;
  is_forecast: boolean;
  projected_income: number;
  projected_expenses: number;
  projected_savings: number;
  projected_cumulative_balance: number;
  lower_bound_balance: number;
  upper_bound_balance: number;
}

export interface ForecastResponse {
  horizon_months: number;
  historical_points: ForecastPoint[];
  forecast_points: ForecastPoint[];
  all_points: ForecastPoint[];
  average_projected_monthly_savings: number;
  confidence_level: 'HIGH' | 'MODERATE';
  methodology: string;
}

export interface Anomaly {
  id: number;
  user_id: number;
  transaction_id?: number;
  reason: string;
  severity: 'LOW' | 'MEDIUM' | 'HIGH';
  confidence_score: number;
  created_at: string;
  transaction?: Transaction;
}

export interface AnomalySummary {
  total_anomalies: number;
  high_severity_count: number;
  medium_severity_count: number;
  low_severity_count: number;
  items: Anomaly[];
}

export interface Insight {
  id: number;
  user_id: number;
  type: string;
  title: string;
  description: string;
  severity: 'INFO' | 'WARNING' | 'SUCCESS';
  is_read: boolean;
  created_at: string;
}

export interface InsightSummary {
  unread_count: number;
  total_count: number;
  insights: Insight[];
}

export interface CopilotMetricCard {
  title: string;
  value: string;
  subtitle?: string;
  trend?: string;
}

export interface CopilotResponse {
  query: string;
  intent: string;
  answer: string;
  direct_metrics: CopilotMetricCard[];
  data_table?: Array<Record<string, any>>;
  suggested_followups: string[];
  confidence: number;
}
