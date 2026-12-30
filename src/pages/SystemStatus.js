import { useState } from "react";
import { useQuery, useMutation } from "@tanstack/react-query";
import { apiFetch } from "../api/base44Client";
import { Button } from "../components/ui/button";
import { Badge } from "../components/ui/badge";
import { Switch } from "../components/ui/switch";
import { Label } from "../components/ui/label";
import { Skeleton } from "../components/ui/skeleton";
import {
  Activity,
  RefreshCw,
  Play,
  CheckCircle2,
  AlertTriangle,
  XCircle,
  HelpCircle,
  MinusCircle,
  ChevronDown,
  Database,
  Globe,
  Server,
  Settings,
  Clock,
  Zap,
  Calculator,
  Download,
  BarChart3,
  Shield,
  Bell,
  BellRing,
  Mail
} from "lucide-react";
import { cn } from "../lib/utils";
import { motion, AnimatePresence } from "framer-motion";
import { formatAsOf, formatFromNow, formatStopAge } from "../lib/statusTime";
import { todayLocal } from "../lib/localDate";
import { PAGE_LABELS } from "../lib/pageLabels";
import OnwardLink from "../components/ui/OnwardLink";

// Stop Freshness panel — figures come from GET /positions/stop-freshness, not the browser.
function StopFreshnessPanel({ stopFreshness }) {
  const { data, isLoading, isError, refetch } = stopFreshness;

  const muted = "text-sm text-slate-600 dark:text-slate-400";
  let body;
  if (isLoading) {
    body = <Skeleton className="h-5 w-full" />;
  } else if (isError || !data || Array.isArray(data) || typeof data.open_positions !== 'number') {
    body = (
      <p className={muted}>
        <span data-testid="stop-freshness-unavailable">Stop freshness unavailable.</span>{" "}
        <button
          type="button"
          onClick={() => refetch()}
          data-testid="stop-freshness-retry"
          className="text-sm font-medium text-app-accent underline-offset-2 hover:underline"
        >
          Retry
        </button>
      </p>
    );
  } else if (data.open_positions === 0) {
    body = <p className={muted}>No open positions.</p>;
  } else {
    const hasAges = data.median_age_hours !== null && data.median_age_hours !== undefined;
    body = (
      <div className="space-y-2">
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <div>
            <p className="text-xs text-slate-600 dark:text-slate-400">Median stop age</p>
            <p data-testid="stop-freshness-median" className="text-lg font-semibold text-slate-900 dark:text-white">
              {hasAges ? formatStopAge(data.median_age_hours) : '—'}
            </p>
          </div>
          <div>
            <p className="text-xs text-slate-600 dark:text-slate-400">Oldest stop</p>
            <p
              data-testid="stop-freshness-max"
              title={data.oldest_stop_calculated_at || undefined}
              className="text-lg font-semibold text-slate-900 dark:text-white"
            >
              {hasAges ? `${formatStopAge(data.max_age_hours)} · ${data.oldest_ticker}` : '—'}
            </p>
          </div>
          <div>
            <p className="text-xs text-slate-600 dark:text-slate-400">Coverage</p>
            <p data-testid="stop-freshness-coverage" className="text-lg font-semibold text-slate-900 dark:text-white">
              {data.recalculated_positions} of {data.open_positions} open positions
            </p>
            {data.never_recalculated > 0 && (
              <>
                <p data-testid="stop-freshness-never" className="text-xs text-slate-600 dark:text-slate-400">
                  {data.never_recalculated} never recalculated
                </p>
                <p data-testid="stop-freshness-never-hint" className="text-xs text-slate-600 dark:text-slate-400">
                  A stop is first recalculated after the position's grace period ends, by the nightly job or when Positions loads.
                </p>
              </>
            )}
          </div>
        </div>
        <p className="text-xs text-slate-600 dark:text-slate-400">As of {formatAsOf(data.as_of)}</p>
      </div>
    );
  }

  return (
    <div data-testid="stop-freshness-panel" className="p-5 rounded-xl border bg-white dark:bg-slate-800/50 border-slate-200 dark:border-slate-700/50">
      <h2 className="text-xl font-bold text-slate-900 dark:text-white mb-4">Stop Freshness</h2>
      {body}
    </div>
  );
}

export default function SystemStatus() {
  const [autoRefresh, setAutoRefresh] = useState(false);
  const [expandedComponents, setExpandedComponents] = useState({});
  const [expandedValidations, setExpandedValidations] = useState({});
  const [expandedCategory, setExpandedCategory] = useState({});
  const [testResults, setTestResults] = useState(null);
  const [validationResults, setValidationResults] = useState(null);

  // Get API URL from environment variable
  const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

  // Helper to categorize endpoints
  const categorizeEndpoint = (endpointName) => {
    // Check more specific patterns first
    if (endpointName.includes('/analytics')) return 'Analytics';
    // ST-04 (EPIC-01, v9.8, BLG-FE-191): /replay/run (added v9.7, EPIC-01/ST-01b) has no case
    // here, so it silently fell into 'Other'. Grouped under 'Analytics' to match the app's own
    // nav taxonomy (src/Layout.js NAV_GROUPS — Replay lives in the Analytics group, not Trading).
    if (endpointName.includes('/replay')) return 'Analytics';
    // ST-28 (EPIC-04, v9.14, BLG-FE-217): /reports/* fell into 'Other'. Analytics, as Reports
    // sits in the Analytics nav group (system_status.md v1.4 §Endpoint Test Category Labels).
    if (endpointName.includes('/reports')) return 'Analytics';
    if (endpointName.includes('/validate')) return 'Validation';
    if (endpointName.includes('/alerts') || endpointName.includes('/price-alerts')) return 'Alerts';
    if (endpointName.includes('/notifications')) return 'Notifications';
    if (endpointName.includes('/digest')) return 'Digest';
    if (endpointName.includes('/position') || endpointName.includes('/portfolio')) return 'Portfolio';
    if (endpointName.includes('/trades') || endpointName.includes('/saved-filters')) return 'Trading';
    if (endpointName.includes('/cash')) return 'Cash Management';
    if (endpointName.includes('/signals') || endpointName.includes('/market')) return 'Market Data';
    if (endpointName.includes('/settings')) return 'Configuration';
    if (endpointName.includes('/ai')) return 'AI';
    // Check for core LAST (most general)
    if (endpointName.includes('/health') || endpointName === 'GET /' || endpointName.includes('/changelog')) return 'Core';
    return 'Other';
  };

  // Group tests by category
  const groupTestsByCategory = (results) => {
    const grouped = {};
    results?.forEach(test => {
      const category = categorizeEndpoint(test.endpoint);
      if (!grouped[category]) {
        grouped[category] = [];
      }
      grouped[category].push(test);
    });
    return grouped;
  };

  // Category icons and colors
  const categoryConfig = {
    'Core': { icon: Server, color: 'text-blue-800 dark:text-blue-400', bg: 'bg-blue-500/10', border: 'border-blue-500/30' },
    'Configuration': { icon: Settings, color: 'text-purple-800 dark:text-purple-400', bg: 'bg-purple-500/10', border: 'border-purple-500/30' },
    'Portfolio': { icon: Database, color: 'text-green-800 dark:text-green-400', bg: 'bg-green-500/10', border: 'border-green-500/30' },
    'Trading': { icon: Activity, color: 'text-cyan-800 dark:text-cyan-400', bg: 'bg-cyan-500/10', border: 'border-cyan-500/30' },
    'Cash Management': { icon: Zap, color: 'text-amber-800 dark:text-amber-400', bg: 'bg-amber-500/10', border: 'border-amber-500/30' },
    'Market Data': { icon: Globe, color: 'text-indigo-800 dark:text-indigo-400', bg: 'bg-indigo-500/10', border: 'border-indigo-500/30' },
    'Analytics': { icon: BarChart3, color: 'text-violet-800 dark:text-violet-400', bg: 'bg-violet-500/10', border: 'border-violet-500/30' },
    'Validation': { icon: Shield, color: 'text-emerald-800 dark:text-emerald-400', bg: 'bg-emerald-500/10', border: 'border-emerald-500/30' },
    'Alerts': { icon: Bell, color: 'text-rose-800 dark:text-rose-400', bg: 'bg-rose-500/10', border: 'border-rose-500/30' },
    'Notifications': { icon: BellRing, color: 'text-orange-800 dark:text-orange-400', bg: 'bg-orange-500/10', border: 'border-orange-500/30' },
    'Digest': { icon: Mail, color: 'text-teal-800 dark:text-teal-400', bg: 'bg-teal-500/10', border: 'border-teal-500/30' },
    'Other': { icon: HelpCircle, color: 'text-slate-600 dark:text-slate-400', bg: 'bg-slate-500/10', border: 'border-slate-300 dark:border-slate-500/30' }
  };

  // Fetch health status
  const { data: healthData, isLoading: healthLoading, error: healthError, refetch: refetchHealth } = useQuery({
    queryKey: ['systemHealth'],
    queryFn: async () => {
      console.log(`Fetching: ${API_URL}/health/detailed`);
      const response = await apiFetch(`${API_URL}/health/detailed`, {
        method: 'GET',
        headers: {
          'Accept': 'application/json',
          'Content-Type': 'application/json',
        },
        mode: 'cors',
      });
      
      console.log('Health response status:', response.status);
      
      if (!response.ok) {
        const text = await response.text();
        console.error('Health response error:', text);
        throw new Error(`HTTP ${response.status}: ${text}`);
      }
      
      const data = await response.json();
      console.log('Health data:', data);
      return data;
    },
    refetchInterval: autoRefresh ? 5000 : false,
    retry: false,
  });

  // Stop Freshness panel. Follows Refresh Health and Auto-refresh (ST-04, BLG-FE-233, v9.21).
  const stopFreshness = useQuery({
    queryKey: ['stopFreshness'],
    queryFn: async () => {
      const response = await apiFetch(`${API_URL}/positions/stop-freshness`);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const json = await response.json();
      return json.data;
    },
    refetchInterval: autoRefresh ? 5000 : false,
    retry: false,
  });

  const refreshHealth = () => {
    refetchHealth();
    stopFreshness.refetch();
  };

  // Fetch endpoint tests
  // React Query v5: useMutation renamed isLoading → isPending; data is stored in local state
  // via onSuccess to guarantee re-render (React Query v5 mutation data reactivity change).
  const { isPending: testLoading, error: testError, mutate: runTests } = useMutation({
    mutationFn: async () => {
      console.log(`Posting to: ${API_URL}/test/endpoints`);
      const response = await apiFetch(`${API_URL}/test/endpoints`, {
        method: 'POST',
        headers: {
          'Accept': 'application/json',
          'Content-Type': 'application/json',
        },
        mode: 'cors',
      });

      console.log('Test response status:', response.status);

      if (!response.ok) {
        const text = await response.text();
        console.error('Test response error:', text);
        throw new Error(`HTTP ${response.status}: ${text}`);
      }

      const data = await response.json();
      console.log('Test data:', data);
      return data;
    },
    onSuccess: (data) => setTestResults(data),
  });

  // Fetch validation data
  const { isPending: validationLoading, error: validationError, mutate: runValidation } = useMutation({
    mutationFn: async () => {
      console.log(`Posting to: ${API_URL}/validate/calculations`);
      const response = await apiFetch(`${API_URL}/validate/calculations`, {
        method: 'POST',
        headers: {
          'Accept': 'application/json',
          'Content-Type': 'application/json',
        },
        mode: 'cors',
      });

      console.log('Validation response status:', response.status);

      if (!response.ok) {
        const text = await response.text();
        console.error('Validation response error:', text);
        throw new Error(`HTTP ${response.status}: ${text}`);
      }

      const data = await response.json();
      console.log('Validation data:', data);
      return data;
    },
    onSuccess: (data) => setValidationResults(data),
  });

  const toggleComponentExpanded = (component) => {
    setExpandedComponents(prev => ({
      ...prev,
      [component]: !prev[component]
    }));
  };

  const toggleValidationExpanded = (metric) => {
    setExpandedValidations(prev => ({
      ...prev,
      [metric]: !prev[metric]
    }));
  };

  const toggleCategoryExpanded = (category) => {
    setExpandedCategory(prev => ({
      ...prev,
      [category]: !prev[category]
    }));
  };

  const exportValidationCSV = () => {
    if (!validationResults?.data?.validations) return;

    const headers = ['Metric', 'Expected', 'Actual', 'Difference', 'Status', 'Timestamp'];
    const rows = validationResults.data.validations.map(v => [
      v.metric,
      v.expected,
      v.actual,
      v.diff,
      v.status,
      validationResults.data.timestamp || new Date().toISOString()
    ]);

    const csv = [
      headers.join(','),
      ...rows.map(row => row.join(','))
    ].join('\n');

    const blob = new Blob([csv], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `validation-${todayLocal()}.csv`;
    a.click();
    window.URL.revokeObjectURL(url);
  };

  const overallStatus = healthData?.status || "unknown";
  const isHealthy = overallStatus === "healthy";
  const isDegraded = overallStatus === "degraded";

  const componentIcons = {
    database: Database,
    yahoo_finance: Globe,
    services: Server,
    config: Settings
  };

  const statusConfig = {
    healthy: { color: "text-emerald-800 dark:text-emerald-400", bg: "bg-emerald-500/20", border: "border-emerald-500/40", icon: CheckCircle2 },
    degraded: { color: "text-yellow-800 dark:text-yellow-400", bg: "bg-yellow-500/20", border: "border-yellow-500/40", icon: AlertTriangle },
    unhealthy: { color: "text-rose-800 dark:text-rose-400", bg: "bg-rose-500/20", border: "border-rose-500/40", icon: XCircle },
    unknown: { color: "text-slate-600 dark:text-slate-400", bg: "bg-slate-500/20", border: "border-slate-300 dark:border-slate-500/40", icon: HelpCircle }
  };

  const testStatusConfig = {
    pass: { color: "text-emerald-800 dark:text-emerald-400", bg: "bg-emerald-500/10", border: "border-emerald-500/30", icon: CheckCircle2 },
    fail: { color: "text-rose-800 dark:text-rose-400", bg: "bg-rose-500/10", border: "border-rose-500/30", icon: XCircle },
    error: { color: "text-yellow-800 dark:text-yellow-400", bg: "bg-yellow-500/10", border: "border-yellow-500/30", icon: AlertTriangle },
    warn: { color: "text-amber-800 dark:text-amber-400", bg: "bg-amber-500/10", border: "border-amber-500/30", icon: AlertTriangle },
    skipped: { color: "text-slate-600 dark:text-slate-400", bg: "bg-slate-500/10", border: "border-slate-300 dark:border-slate-500/40", icon: MinusCircle }
  };

  // Access nested summary object from backend response
  const totalTests = testResults?.summary?.total || 0;
  const passedTests = testResults?.summary?.passed || 0;
  const failedTests = testResults?.summary?.failed || 0;
  const errorTests = testResults?.summary?.errors || 0;
  const skippedTests = testResults?.summary?.skipped || 0;
  const successRate = testResults?.summary?.success_rate ?? null;

  // Validation summary
  const totalValidations = validationResults?.data?.summary?.total || 0;
  const passedValidations = validationResults?.data?.summary?.passed || 0;
  const failedValidations = validationResults?.data?.summary?.failed || 0;
  const warnedValidations = validationResults?.data?.summary?.warned || 0;

  // Group tests by category
  const groupedTests = testResults?.results ? groupTestsByCategory(testResults.results) : {};

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold bg-gradient-to-r from-cyan-400 to-violet-400 bg-clip-text text-transparent">
            {PAGE_LABELS.SystemStatus}
          </h1>
          <p className="text-slate-600 dark:text-slate-400 mt-1">Monitor system health and validate calculations</p>
          {/* navigation.md v2.0 §Onward Links (ST-03, BLG-FE-252) */}
          <div className="mt-2">
            <OnwardLink to="/Settings" label={PAGE_LABELS.Settings} />
          </div>
        </div>
        <div className="flex flex-wrap items-center gap-3">
          <div className="flex items-center gap-2 px-3 py-2 rounded-lg bg-app-raised border border-app-line">
            <Switch
              checked={autoRefresh}
              onCheckedChange={setAutoRefresh}
              id="auto-refresh"
            />
            <Label htmlFor="auto-refresh" className="text-sm text-slate-700 dark:text-slate-300 cursor-pointer">
              Auto-refresh
            </Label>
          </div>
          <Button
            onClick={refreshHealth}
            disabled={healthLoading}
            className="bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 border border-slate-200 dark:border-slate-700 text-app-fg"
          >
            <RefreshCw className={cn("w-4 h-4 mr-2", healthLoading && "animate-spin")} />
            Refresh Health
          </Button>
          <Button
            onClick={() => runTests()}
            disabled={testLoading}
          >
            <Play className="w-4 h-4 mr-2" />
            Run Tests
          </Button>
        </div>
      </div>

      {/* Show error if fetch failed */}
      {healthError && (
        <div className="p-4 rounded-lg bg-rose-500/10 border border-rose-500/30 text-rose-800 dark:text-rose-300">
          <div className="font-bold mb-2">❌ Health Check Failed:</div>
          <div className="text-sm">{healthError.message}</div>
          <div className="text-xs mt-2 opacity-70">
            This usually means CORS is blocking the request or the backend is not running.
          </div>
        </div>
      )}

      {testError && (
        <div className="p-4 rounded-lg bg-rose-500/10 border border-rose-500/30 text-rose-800 dark:text-rose-300">
          <div className="font-bold mb-2">❌ Endpoint Tests Failed:</div>
          <div className="text-sm">{testError.message}</div>
        </div>
      )}

      {validationError && (
        <div className="p-4 rounded-lg bg-rose-500/10 border border-rose-500/30 text-rose-800 dark:text-rose-300">
          <div className="font-bold mb-2">❌ Validation Failed:</div>
          <div className="text-sm">{validationError.message}</div>
        </div>
      )}

      {/* Overall Status Hero Card */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className={cn(
          "p-8 rounded-2xl border-2 backdrop-blur-sm",
          isHealthy && "bg-gradient-to-br from-emerald-500/20 to-emerald-600/10 border-emerald-500/40",
          isDegraded && "bg-gradient-to-br from-yellow-500/20 to-yellow-600/10 border-yellow-500/40",
          !isHealthy && !isDegraded && "bg-app-card border-slate-300 dark:border-slate-500/40"
        )}
      >
        {healthLoading ? (
          <div className="flex items-center justify-center py-12">
            <div className="text-center">
              <RefreshCw className="w-12 h-12 text-app-muted animate-spin mx-auto mb-4" />
              <p className="text-slate-600 dark:text-slate-400">Loading system status...</p>
            </div>
          </div>
        ) : (
          <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-6">
            <div className="flex items-center gap-6">
              <div className={cn(
                "w-20 h-20 rounded-2xl flex items-center justify-center",
                isHealthy && "bg-emerald-500/30",
                isDegraded && "bg-yellow-500/30",
                !isHealthy && !isDegraded && "bg-slate-500/30"
              )}>
                {isHealthy && <CheckCircle2 className="w-12 h-12 text-app-positive" />}
                {isDegraded && <AlertTriangle className="w-12 h-12 text-yellow-700 dark:text-yellow-400" />}
                {!isHealthy && !isDegraded && <Activity className="w-12 h-12 text-app-muted" />}
              </div>
              <div>
                <h2 className={cn(
                  "text-4xl font-bold mb-2",
                  isHealthy && "text-app-positive",
                  isDegraded && "text-yellow-700 dark:text-yellow-400",
                  !isHealthy && !isDegraded && "text-slate-600 dark:text-slate-400"
                )}>
                  {isHealthy && "Healthy"}
                  {isDegraded && "Degraded"}
                  {!isHealthy && !isDegraded && "Unknown"}
                </h2>
                <p className="text-slate-700 dark:text-slate-300 text-lg">
                  {isHealthy && "System is operating normally"}
                  {isDegraded && "System is experiencing issues"}
                  {!isHealthy && !isDegraded && "System status unknown"}
                </p>
              </div>
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-900/40 border border-app-line">
                <div className="flex items-center gap-2 text-slate-600 dark:text-slate-400 text-sm mb-1">
                  <Zap className="w-4 h-4" />
                  Response Time
                </div>
                <p className="text-2xl font-bold text-app-fg">
                  {healthData?.response_time_ms?.toFixed(1) || "0.0"}ms
                </p>
              </div>
              <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-900/40 border border-app-line">
                <div className="flex items-center gap-2 text-slate-600 dark:text-slate-400 text-sm mb-1">
                  <Clock className="w-4 h-4" />
                  Last Updated
                </div>
                <p className="text-sm font-medium text-app-fg">
                  {formatFromNow(healthData?.timestamp)}
                </p>
              </div>
            </div>
          </div>
        )}
      </motion.div>

      {/* Component Health Checks */}
      <div>
        <h2 className="text-xl font-bold text-app-fg mb-4">Component Health Checks</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {healthData?.checks && Object.entries(healthData.checks).map(([key, component]) => {
            const Icon = componentIcons[key] || Server;
            const config = statusConfig[component.status] || statusConfig.unknown;
            const StatusIcon = config.icon;
            const isExpanded = expandedComponents[key];

            return (
              <motion.div
                key={key}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                className={cn(
                  "p-5 rounded-xl border backdrop-blur-sm",
                  config.bg,
                  config.border
                )}
              >
                <div className="flex items-start justify-between mb-3">
                  <div className="flex items-center gap-3">
                    <div className={cn("p-2 rounded-lg bg-slate-50 dark:bg-slate-900/40")}>
                      <Icon className="w-5 h-5 text-slate-700 dark:text-slate-300" />
                    </div>
                    <div>
                      <h3 className="font-semibold text-app-fg capitalize">
                        {key.replace(/_/g, ' ').replace(/([A-Z])/g, ' $1').trim()}
                      </h3>
                      <Badge variant="outline" className={cn("mt-1 border", config.color, config.border)}>
                        <StatusIcon className="w-3 h-3 mr-1" />
                        {component.status}
                      </Badge>
                    </div>
                  </div>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => toggleComponentExpanded(key)}
                    aria-label={`${isExpanded ? "Hide" : "Show"} ${key} details`}
                    aria-expanded={isExpanded}
                    className="text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white"
                  >
                    <ChevronDown className={cn(
                      "w-4 h-4 transition-transform motion-reduce:transition-none",
                      isExpanded && "rotate-180"
                    )} />
                  </Button>
                </div>

                <AnimatePresence>
                  {isExpanded && component.details && (
                    <motion.div
                      initial={{ opacity: 0, height: 0 }}
                      animate={{ opacity: 1, height: "auto" }}
                      exit={{ opacity: 0, height: 0 }}
                      className="mt-3 pt-3 border-t border-app-line"
                    >
                      <pre className="text-xs text-slate-700 dark:text-slate-300 bg-slate-50 dark:bg-slate-900/60 p-3 rounded-lg overflow-x-auto">
                        {JSON.stringify(component.details, null, 2)}
                      </pre>
                    </motion.div>
                  )}
                </AnimatePresence>
              </motion.div>
            );
          })}
        </div>
      </div>

      {/* Stop Freshness (ST-10, v9.13) — after Component Health Checks, before Endpoint Tests */}
      <StopFreshnessPanel stopFreshness={stopFreshness} />

      {/* Endpoint Tests Section */}
      <div>
        <div className="flex items-center justify-between mb-4">
          <div>
            <h2 className="text-xl font-bold text-app-fg">Endpoint Tests</h2>
            <p className="text-slate-600 dark:text-slate-400 text-sm mt-1">Testing {totalTests} endpoints across all system modules</p>
          </div>
          {testResults && (
            <div className="flex items-center gap-3">
              <div className="flex items-center gap-2 text-sm">
                <span className="text-slate-600 dark:text-slate-400">Total:</span>
                <span className="font-bold text-app-fg">{totalTests}</span>
              </div>
              <div className="flex items-center gap-2 text-sm">
                <span className="text-slate-600 dark:text-slate-400">Passed:</span>
                <span className="font-bold text-app-positive">{passedTests}</span>
              </div>
              {failedTests > 0 && (
                <div className="flex items-center gap-2 text-sm">
                  <span className="text-slate-600 dark:text-slate-400">Failed:</span>
                  <span className="font-bold text-app-negative">{failedTests}</span>
                </div>
              )}
              {errorTests > 0 && (
                <div className="flex items-center gap-2 text-sm">
                  <span className="text-slate-600 dark:text-slate-400">Errors:</span>
                  <span className="font-bold text-yellow-700 dark:text-yellow-400">{errorTests}</span>
                </div>
              )}
              {skippedTests > 0 && (
                <div className="flex items-center gap-2 text-sm" data-testid="tests-skipped">
                  <span className="text-slate-600 dark:text-slate-400">Skipped:</span>
                  <span className="font-bold text-app-muted">{skippedTests}</span>
                </div>
              )}
              <div className="flex items-center gap-2 text-sm">
                <span className="text-slate-600 dark:text-slate-400">Success Rate:</span>
                <span className={cn(
                  "font-bold",
                  successRate === null ? "text-app-muted" :
                  successRate === 100 ? "text-app-positive" :
                  successRate >= 90 ? "text-yellow-700 dark:text-yellow-400" :
                  "text-app-negative"
                )} data-testid="tests-success-rate">{successRate === null ? "—" : `${successRate.toFixed(1)}%`}</span>
              </div>
            </div>
          )}
        </div>
        {skippedTests > 0 && (
          <p className="text-xs text-app-muted -mt-2 mb-4" data-testid="tests-skipped-note">
            {skippedTests === 1
              ? "1 check changes data, so it is not run on the live app."
              : `${skippedTests} checks change data, so they are not run on the live app.`}
          </p>
        )}

        {testLoading ? (
          <div className="flex items-center justify-center py-12 bg-slate-50 dark:bg-slate-800/30 rounded-xl border border-app-line">
            <div className="text-center">
              <RefreshCw className="w-10 h-10 text-app-muted animate-spin mx-auto mb-3" />
              <p className="text-slate-600 dark:text-slate-400">Running endpoint tests...</p>
              <p className="text-slate-600 dark:text-slate-400 text-sm mt-1">This may take 10-30 seconds</p>
            </div>
          </div>
        ) : !testResults ? (
          <div className="flex items-center justify-center py-12 bg-slate-50 dark:bg-slate-800/30 rounded-xl border border-app-line">
            <div className="text-center">
              <Play className="w-10 h-10 text-app-muted mx-auto mb-3" />
              <p className="text-slate-600 dark:text-slate-400">Click 'Run Tests' to verify all endpoints</p>
              <p className="text-slate-600 dark:text-slate-400 text-sm mt-1">Tests {totalTests || '133'} endpoints</p>
            </div>
          </div>
        ) : (
          <div className="space-y-4">
            {/* Categorized Tests */}
            {Object.entries(groupedTests).map(([category, tests]) => {
              const config = categoryConfig[category] || categoryConfig.Other;
              const CategoryIcon = config.icon;
              const isExpanded = expandedCategory[category] !== false; // Default to expanded
              const categoryPassed = tests.filter(t => t.status === 'pass').length;
              const categoryRun = tests.filter(t => t.status !== 'skipped').length;

              return (
                <div key={category} className={cn("rounded-xl border", config.bg, config.border)}>
                  <button
                    onClick={() => toggleCategoryExpanded(category)}
                    className="w-full p-4 flex items-center justify-between hover:bg-slate-100 dark:hover:bg-slate-900/20 transition-colors"
                  >
                    <div className="flex items-center gap-3">
                      <CategoryIcon className={cn("w-5 h-5", config.color)} />
                      <span className="font-semibold text-app-fg">{category}</span>
                      <Badge variant="outline" className="text-slate-700 dark:text-slate-300">
                        {categoryRun === 0 ? "Skipped" : `${categoryPassed}/${categoryRun}`}
                      </Badge>
                    </div>
                    <ChevronDown className={cn(
                      "w-4 h-4 text-slate-600 dark:text-slate-400 transition-transform motion-reduce:transition-none",
                      isExpanded && "rotate-180"
                    )} />
                  </button>

                  <AnimatePresence>
                    {isExpanded && (
                      <motion.div
                        initial={{ opacity: 0, height: 0 }}
                        animate={{ opacity: 1, height: "auto" }}
                        exit={{ opacity: 0, height: 0 }}
                        className="border-t border-app-line"
                      >
                        <div className="p-2 space-y-2">
                          {tests.map((test, index) => {
                            const testConfig = testStatusConfig[test.status] || testStatusConfig.error;
                            const StatusIcon = testConfig.icon;

                            return (
                              <motion.div
                                key={index}
                                initial={{ opacity: 0, x: -20 }}
                                animate={{ opacity: 1, x: 0 }}
                                transition={{ delay: Math.min(index, 9) * 0.02, duration: 0.3 }}
                                className={cn(
                                  "p-3 rounded-lg border flex items-center justify-between",
                                  testConfig.bg,
                                  testConfig.border
                                )}
                              >
                                <div className="flex items-center gap-3 flex-1">
                                  <StatusIcon className={cn("w-4 h-4", testConfig.color)} />
                                  <div className="flex-1">
                                    <p className="font-medium text-app-fg text-sm">{test.endpoint}</p>
                                    {(test.error || test.status === 'skipped') && (
                                      <p className="text-xs text-slate-600 dark:text-slate-400 mt-1 truncate max-w-md">
                                        {test.status === 'skipped' ? "Not run on the live app" : test.error}
                                      </p>
                                    )}
                                  </div>
                                </div>
                                <div className="flex items-center gap-2">
                                  {test.status_code && (
                                    <Badge variant="outline" className="text-slate-700 dark:text-slate-300 text-xs">
                                      {test.status_code}
                                    </Badge>
                                  )}
                                  {test.response_time_ms && (
                                    <div className="text-right">
                                      <p className="text-xs font-bold text-app-fg">{test.response_time_ms.toFixed(0)}ms</p>
                                    </div>
                                  )}
                                </div>
                              </motion.div>
                            );
                          })}
                        </div>
                      </motion.div>
                    )}
                  </AnimatePresence>
                </div>
              );
            })}
          </div>
        )}
      </div>

      {/* Data Validation Section */}
      <div>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-bold text-app-fg">Data Validation</h2>
          {validationResults && (
            <div className="flex items-center gap-3">
              <div className="flex items-center gap-2 text-sm">
                <span className="text-slate-600 dark:text-slate-400">Total:</span>
                <span className="font-bold text-app-fg">{totalValidations}</span>
              </div>
              <div className="flex items-center gap-2 text-sm">
                <span className="text-slate-600 dark:text-slate-400">Passed:</span>
                <span className="font-bold text-app-positive">{passedValidations}</span>
              </div>
              {warnedValidations > 0 && (
                <div className="flex items-center gap-2 text-sm">
                  <span className="text-slate-600 dark:text-slate-400">Warned:</span>
                  <span className="font-bold text-app-warning">{warnedValidations}</span>
                </div>
              )}
              {failedValidations > 0 && (
                <div className="flex items-center gap-2 text-sm">
                  <span className="text-slate-600 dark:text-slate-400">Failed:</span>
                  <span className="font-bold text-app-negative">{failedValidations}</span>
                </div>
              )}
              <Button
                onClick={exportValidationCSV}
                variant="outline"
                size="sm"
                className="bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 border border-slate-200 dark:border-slate-700 text-app-fg"
              >
                <Download className="w-4 h-4 mr-2" />
                Export CSV
              </Button>
            </div>
          )}
        </div>

        {validationLoading ? (
          <div className="flex items-center justify-center py-12 bg-slate-50 dark:bg-slate-800/30 rounded-xl border border-app-line">
            <div className="text-center">
              <RefreshCw className="w-10 h-10 text-app-muted animate-spin mx-auto mb-3" />
              <p className="text-slate-600 dark:text-slate-400">Running validation checks...</p>
              <p className="text-slate-600 dark:text-slate-400 text-sm mt-1">Validating calculations...</p>
            </div>
          </div>
        ) : !validationResults ? (
          <div className="flex items-center justify-center py-12 bg-slate-50 dark:bg-slate-800/30 rounded-xl border border-app-line">
            <div className="text-center">
              <Calculator className="w-10 h-10 text-app-muted mx-auto mb-3" />
              <p className="text-slate-600 dark:text-slate-400">Click 'Run Validation' to verify calculations</p>
              <p className="text-slate-600 dark:text-slate-400 text-sm mt-1">Validates 12 metrics</p>
              <Button
                onClick={() => runValidation()}
                className="mt-4"
              >
                <Play className="w-4 h-4 mr-2" />
                Run Validation
              </Button>
            </div>
          </div>
        ) : (
          <div className="space-y-3">
            {validationResults.data?.validations?.map((validation, index) => {
              const config = testStatusConfig[validation.status] || testStatusConfig.error;
              const StatusIcon = config.icon;
              const isExpanded = expandedValidations[validation.metric];

              return (
                <motion.div
                  key={index}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: Math.min(index, 3) * 0.05, duration: 0.3 }}
                  className={cn(
                    "p-4 rounded-xl border backdrop-blur-sm",
                    config.bg,
                    config.border
                  )}
                >
                  <div className="flex items-start justify-between mb-3">
                    <div className="flex items-center gap-3 flex-1">
                      <StatusIcon className={cn("w-5 h-5", config.color)} />
                      <div className="flex-1">
                        <h3 className="font-semibold text-app-fg capitalize">
                          {validation.metric.replace(/_/g, ' ')}
                        </h3>
                        <Badge variant="outline" className={cn("mt-1 border", config.color, config.border)}>
                          {validation.status.toUpperCase()}
                        </Badge>
                      </div>
                    </div>
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => toggleValidationExpanded(validation.metric)}
                      aria-label={`${isExpanded ? "Hide" : "Show"} ${validation.metric.replace(/_/g, ' ')} details`}
                      className="text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white"
                    >
                      <ChevronDown className={cn(
                        "w-4 h-4 transition-transform motion-reduce:transition-none",
                        isExpanded && "rotate-180"
                      )} />
                    </Button>
                  </div>

                  <div className="grid grid-cols-3 gap-4 mb-3">
                    <div>
                      <p className="text-xs text-slate-600 dark:text-slate-400 mb-1">Expected</p>
                      <p className="font-mono text-sm text-app-fg">{validation.expected}</p>
                    </div>
                    <div>
                      <p className="text-xs text-slate-600 dark:text-slate-400 mb-1">Actual</p>
                      <p className="font-mono text-sm text-app-fg">{validation.actual}</p>
                    </div>
                    <div>
                      <p className="text-xs text-slate-600 dark:text-slate-400 mb-1">Difference</p>
                      <p className={cn(
                        "font-mono text-sm",
                        validation.status === 'pass' ? "text-app-positive" :
                        validation.status === 'warn' ? "text-app-warning" :
                        "text-app-negative"
                      )}>
                        {validation.diff} 
                        {validation.diff_percent && ` (${validation.diff_percent}%)`}
                      </p>
                    </div>
                  </div>

                  <div className={cn(
                    "px-3 py-2 rounded-lg text-sm",
                    validation.status === 'pass' && "bg-emerald-500/10 text-emerald-800 dark:text-emerald-400",
                    validation.status === 'warn' && "bg-amber-500/10 text-amber-800 dark:text-amber-400",
                    validation.status === 'fail' && "bg-rose-500/10 text-rose-800 dark:text-rose-400"
                  )}>
                    {validation.status === 'pass' && `✓ Within tolerance (±${validation.tolerance})`}
                    {validation.status === 'warn' && `⚠ Near tolerance limit (±${validation.tolerance})`}
                    {validation.status === 'fail' && `✗ Outside tolerance (±${validation.tolerance})`}
                  </div>

                  <AnimatePresence>
                    {isExpanded && validation.formula && (
                      <motion.div
                        initial={{ opacity: 0, height: 0 }}
                        animate={{ opacity: 1, height: "auto" }}
                        exit={{ opacity: 0, height: 0 }}
                        className="mt-3 pt-3 border-t border-app-line"
                      >
                        <h4 className="text-sm font-medium text-slate-700 dark:text-slate-300 mb-2">
                          Calculation Details
                        </h4>
                        <div className="text-xs text-slate-600 dark:text-slate-400 bg-slate-50 dark:bg-slate-900/50 p-3 rounded space-y-1">
                          <p><span className="text-slate-600 dark:text-slate-400">Formula:</span> {validation.formula}</p>
                          {validation.method && (
                            <p><span className="text-slate-600 dark:text-slate-400">Method:</span> {validation.method}</p>
                          )}
                          {validation.data_points && (
                            <p><span className="text-slate-600 dark:text-slate-400">Data Points:</span> {validation.data_points}</p>
                          )}
                        </div>
                      </motion.div>
                    )}
                  </AnimatePresence>
                </motion.div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
