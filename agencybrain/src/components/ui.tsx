import type { ButtonHTMLAttributes, InputHTMLAttributes, ReactNode } from "react";

// Small hand-rolled primitives. States: hover, focus-visible, disabled.

const focus =
  "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent";

type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: "primary" | "ghost";
};

export function Button({ variant = "primary", className = "", ...props }: ButtonProps) {
  const base =
    "inline-flex min-h-11 items-center justify-center gap-2 rounded-[10px] px-5 text-[15px] font-semibold transition-colors disabled:cursor-not-allowed disabled:opacity-50 " +
    focus;
  const look =
    variant === "primary"
      ? "bg-accent text-accent-ink hover:brightness-110"
      : "border border-line bg-transparent text-ink hover:bg-panel-2";
  return <button className={`${base} ${look} ${className}`} {...props} />;
}

type FieldProps = InputHTMLAttributes<HTMLInputElement> & { label: string; hint?: string };

export function Field({ label, hint, id, className = "", ...props }: FieldProps) {
  const fid = id ?? props.name;
  return (
    <div className="grid gap-1.5">
      <label htmlFor={fid} className="text-sm font-medium">
        {label}
      </label>
      <input
        id={fid}
        className={`min-h-11 rounded-[10px] border border-line bg-bg px-3 text-base text-ink placeholder:text-mute ${focus} ${className}`}
        {...props}
      />
      {hint ? <p className="text-[13px] text-mute">{hint}</p> : null}
    </div>
  );
}

export function Notice({ tone, children }: { tone: "error" | "info"; children: ReactNode }) {
  const color = tone === "error" ? "border-danger text-danger" : "border-line text-mute";
  return (
    <p role={tone === "error" ? "alert" : "status"} className={`rounded-[10px] border px-3 py-2 text-sm ${color}`}>
      {children}
    </p>
  );
}

export function Card({ children, className = "" }: { children: ReactNode; className?: string }) {
  return <section className={`rounded-2xl border border-line bg-panel p-6 ${className}`}>{children}</section>;
}

const tagTone = {
  promise: "bg-promise/15 text-promise",
  asset: "bg-asset/15 text-asset",
  deadline: "bg-deadline/15 text-deadline",
  excerpt: "bg-panel-2 text-mute",
} as const;

export function Tag({ kind, children }: { kind: keyof typeof tagTone; children: ReactNode }) {
  return (
    <span className={`num inline-block self-start whitespace-nowrap rounded-md px-2 py-0.5 text-xs ${tagTone[kind]}`}>
      {children}
    </span>
  );
}

// A meter drawn with divs: value/max as a filled bar.
export function Meter({ value, max, label }: { value: number; max: number; label: string }) {
  const pct = max > 0 ? Math.min(100, Math.round((value / max) * 100)) : 0;
  return (
    <div
      role="meter"
      aria-label={label}
      aria-valuemin={0}
      aria-valuemax={max}
      aria-valuenow={value}
      className="h-1.5 w-full overflow-hidden rounded-full bg-line"
    >
      <div className="h-full rounded-full bg-accent motion-safe:transition-[width]" style={{ width: `${pct}%` }} />
    </div>
  );
}
