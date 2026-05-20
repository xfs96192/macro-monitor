import { clsx, type ClassValue } from "clsx"
import { twMerge } from "tailwind-merge"

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export function fmtNum(v: number | null | undefined, digits = 2): string {
  if (v === null || v === undefined || isNaN(v)) return "—";
  return v.toFixed(digits);
}

export function fmtMonth(d: string): string {
  const [y, m] = d.split("-");
  return `${y.slice(2)}/${parseInt(m, 10)}`;
}
