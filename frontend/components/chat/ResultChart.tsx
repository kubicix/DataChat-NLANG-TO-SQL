"use client";

import { useMemo } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import type { ResultData } from "@/lib/types";

const MIN_ROWS = 2;
const MAX_ROWS = 40;

function isNumeric(v: unknown): boolean {
  return typeof v === "number" || (typeof v === "string" && v.trim() !== "" && !isNaN(Number(v)));
}

function looksSequential(values: unknown[]): boolean {
  // Year/date-ish labels -> line chart reads better than bars.
  return values.every((v) => /^\d{4}(-\d{2})?/.test(String(v)));
}

/** Picks a label + value column from the result and renders a chart, or nothing. */
export function ResultChart({ result }: { result: ResultData }) {
  const chart = useMemo(() => {
    const { columns, rows } = result;
    if (rows.length < MIN_ROWS || rows.length > MAX_ROWS) return null;

    const valueKey = columns.find((c) => rows.every((r) => isNumeric(r[c])));
    const labelKey = columns.find((c) => c !== valueKey);
    if (!valueKey || !labelKey) return null;

    const data = rows.map((r) => ({
      label: String(r[labelKey]),
      value: Number(r[valueKey]),
    }));
    const kind = looksSequential(data.map((d) => d.label)) ? "line" : "bar";
    return { data, kind, valueKey, labelKey };
  }, [result]);

  if (!chart) return null;

  const axisProps = {
    stroke: "#475569",
    tick: { fill: "#94a3b8", fontSize: 11 },
    tickLine: false,
  };
  // interval={0} forces every category label to render and stay aligned with its
  // bar/point; angling keeps long names (e.g. playlist_track) from overlapping.
  const xAxisProps = {
    dataKey: "label",
    interval: 0 as const,
    angle: -35,
    textAnchor: "end" as const,
    height: 64,
    ...axisProps,
  };

  return (
    <div className="h-72 w-full">
      <ResponsiveContainer width="100%" height="100%">
        {chart.kind === "line" ? (
          <LineChart data={chart.data} margin={{ top: 8, right: 12, left: 0, bottom: 8 }}>
            <defs>
              <linearGradient id="dc-stroke" x1="0" y1="0" x2="1" y2="0">
                <stop offset="0%" stopColor="#8b5cf6" />
                <stop offset="50%" stopColor="#ec4899" />
                <stop offset="100%" stopColor="#14b8a6" />
              </linearGradient>
            </defs>
            <CartesianGrid stroke="rgba(255,255,255,0.06)" vertical={false} />
            <XAxis {...xAxisProps} />
            <YAxis {...axisProps} width={48} />
            <Tooltip content={<AuroraTooltip valueKey={chart.valueKey} />} />
            <Line
              type="monotone"
              dataKey="value"
              stroke="url(#dc-stroke)"
              strokeWidth={2.5}
              dot={{ r: 3, fill: "#c084fc" }}
              activeDot={{ r: 5 }}
            />
          </LineChart>
        ) : (
          <BarChart data={chart.data} margin={{ top: 8, right: 12, left: 0, bottom: 8 }}>
            <defs>
              <linearGradient id="dc-bar" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#c084fc" />
                <stop offset="100%" stopColor="#14b8a6" />
              </linearGradient>
            </defs>
            <CartesianGrid stroke="rgba(255,255,255,0.06)" vertical={false} />
            <XAxis {...xAxisProps} />
            <YAxis {...axisProps} width={48} />
            <Tooltip cursor={{ fill: "rgba(255,255,255,0.04)" }} content={<AuroraTooltip valueKey={chart.valueKey} />} />
            <Bar dataKey="value" fill="url(#dc-bar)" radius={[6, 6, 0, 0]} />
          </BarChart>
        )}
      </ResponsiveContainer>
    </div>
  );
}

type TooltipProps = {
  active?: boolean;
  payload?: { payload: { label: string; value: number } }[];
  valueKey: string;
};

function AuroraTooltip({ active, payload, valueKey }: TooltipProps) {
  if (!active || !payload?.length) return null;
  const { label, value } = payload[0].payload;
  return (
    <div className="glass-strong rounded-lg px-3 py-2 text-xs">
      <div className="text-muted">{label}</div>
      <div className="font-mono text-fg">
        {valueKey}: {value.toLocaleString("en-US")}
      </div>
    </div>
  );
}
