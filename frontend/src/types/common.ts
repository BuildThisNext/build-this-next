export interface ApiResponse<T> {
  data?: T;
  error?: string;
  success: boolean;
}

export interface LoadingState {
  isLoading: boolean;
  error: string | null;
}

export interface PaginationMeta {
  currentPage: number;
  totalPages: number;
  totalItems: number;
  itemsPerPage: number;
  hasNextPage: boolean;
  hasPreviousPage: boolean;
}

export interface SelectOption<T = string> {
  value: T;
  label: string;
  disabled?: boolean;
}

export interface TabConfig {
  id: string;
  label: string;
  disabled?: boolean;
}

export interface ExpandableContent {
  isExpanded: boolean;
  content: string;
  maxLength: number;
}

export interface SortConfig<T = string> {
  field: T;
  direction: 'asc' | 'desc';
}

export interface FilterConfig<T = string> {
  field: T;
  value: string | number | boolean;
  operator: 'equals' | 'contains' | 'greater' | 'less' | 'in';
}

export interface SearchConfig {
  query: string;
  fields: string[];
  fuzzy?: boolean;
}

export interface ModalState<T = unknown> {
  isOpen: boolean;
  data?: T;
}

export interface NotificationState {
  id: string;
  type: 'success' | 'error' | 'warning' | 'info';
  message: string;
  duration?: number;
  dismissible?: boolean;
}
