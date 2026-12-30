import { Switch } from "../ui/switch";
import { cn } from "../../lib/utils";
import { motion, AnimatePresence } from "framer-motion";

export default function PreferenceRow({ label, description, enabled, saved, error, onToggle }) {
  return (
    <div className="px-6 py-5">
      <div className="flex items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-3">
            <span className="text-sm font-medium text-app-fg">{label}</span>
            <AnimatePresence>
              {saved && (
                <motion.span
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  exit={{ opacity: 0 }}
                  className="text-xs text-app-positive"
                >
                  Saved
                </motion.span>
              )}
            </AnimatePresence>
          </div>
          <p className="text-xs text-app-muted mt-0.5">{description}</p>
        </div>
        <Switch
          aria-label={label}
          checked={enabled}
          onCheckedChange={onToggle}
          className="data-[state=checked]:bg-cyan-500"
        />
      </div>
      {error && (
        <p className="mt-2 text-xs text-app-negative">{error}</p>
      )}
    </div>
  );
}
