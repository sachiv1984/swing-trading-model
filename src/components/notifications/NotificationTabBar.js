import { Link, useLocation } from "react-router-dom";
import { cn } from "../../lib/utils";

const tabs = [
  { label: "Feed", path: "/notifications" },
  { label: "Preferences", path: "/notifications/preferences" },
  { label: "History", path: "/notifications/history" },
];

export default function NotificationTabBar() {
  const { pathname } = useLocation();
  // HashRouter uses hash — strip leading # and query
  const currentPath = pathname;

  return (
    <div className="flex gap-1 border-b border-app-line">
      {tabs.map((tab) => {
        const isActive = currentPath === tab.path;
        return (
          <Link
            key={tab.path}
            to={tab.path}
            className={cn(
              "px-4 py-2 text-sm font-medium border-b-2 -mb-px transition-colors",
              isActive
                ? "border-cyan-400 text-cyan-700 dark:text-cyan-400"
                : "border-transparent text-app-muted hover:text-app-fg"
            )}
          >
            {tab.label}
          </Link>
        );
      })}
    </div>
  );
}
