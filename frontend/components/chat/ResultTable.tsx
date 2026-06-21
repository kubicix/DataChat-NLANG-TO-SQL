"use client";

import {
  type ColumnDef,
  type SortingState,
  flexRender,
  getCoreRowModel,
  getPaginationRowModel,
  getSortedRowModel,
  useReactTable,
} from "@tanstack/react-table";
import { ArrowDown, ArrowUp, ChevronsUpDown } from "lucide-react";
import { useMemo, useState } from "react";

import type { ResultData } from "@/lib/types";

type Row = Record<string, unknown>;

export function ResultTable({ result }: { result: ResultData }) {
  const [sorting, setSorting] = useState<SortingState>([]);

  const columns = useMemo<ColumnDef<Row>[]>(
    () =>
      result.columns.map((name) => ({
        accessorKey: name,
        header: name,
        cell: (info) => {
          const v = info.getValue();
          return v === null || v === undefined ? "—" : String(v);
        },
      })),
    [result.columns],
  );

  const table = useReactTable({
    data: result.rows as Row[],
    columns,
    state: { sorting },
    onSortingChange: setSorting,
    getCoreRowModel: getCoreRowModel(),
    getSortedRowModel: getSortedRowModel(),
    getPaginationRowModel: getPaginationRowModel(),
    initialState: { pagination: { pageSize: 8 } },
  });

  return (
    <div className="overflow-hidden rounded-xl border border-white/8">
      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead>
            {table.getHeaderGroups().map((hg) => (
              <tr key={hg.id} className="border-b border-white/8 bg-white/[0.03]">
                {hg.headers.map((header) => (
                  <th key={header.id} className="px-3 py-2.5 font-medium text-muted">
                    <button
                      onClick={header.column.getToggleSortingHandler()}
                      className="flex cursor-pointer items-center gap-1.5 font-mono text-xs uppercase tracking-wide transition-colors hover:text-fg"
                    >
                      {flexRender(header.column.columnDef.header, header.getContext())}
                      {{
                        asc: <ArrowUp className="size-3" />,
                        desc: <ArrowDown className="size-3" />,
                      }[header.column.getIsSorted() as string] ?? (
                        <ChevronsUpDown className="size-3 opacity-40" />
                      )}
                    </button>
                  </th>
                ))}
              </tr>
            ))}
          </thead>
          <tbody>
            {table.getRowModel().rows.map((row) => (
              <tr
                key={row.id}
                className="border-b border-white/5 transition-colors hover:bg-white/[0.04]"
              >
                {row.getVisibleCells().map((cell) => (
                  <td key={cell.id} className="px-3 py-2 text-fg/90">
                    {flexRender(cell.column.columnDef.cell, cell.getContext())}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {table.getPageCount() > 1 && (
        <div className="flex items-center justify-between px-3 py-2 text-xs text-muted">
          <span>
            {result.rows.length} rows · page {table.getState().pagination.pageIndex + 1}/
            {table.getPageCount()}
          </span>
          <div className="flex gap-1.5">
            <button
              onClick={() => table.previousPage()}
              disabled={!table.getCanPreviousPage()}
              className="cursor-pointer rounded-md px-2 py-1 transition-colors hover:bg-white/10 disabled:opacity-30"
            >
              Previous
            </button>
            <button
              onClick={() => table.nextPage()}
              disabled={!table.getCanNextPage()}
              className="cursor-pointer rounded-md px-2 py-1 transition-colors hover:bg-white/10 disabled:opacity-30"
            >
              Next
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
