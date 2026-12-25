import * as React from 'react';
type Tone = 'neutral' | 'info' | 'success' | 'warning' | 'danger';
export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> { variant?: 'primary' | 'secondary' | 'plain' | 'danger' }
export interface TextFieldProps extends React.InputHTMLAttributes<HTMLInputElement> { label: string; hint?: string; error?: string }
export interface StatusLabelProps { tone?: Tone; children: React.ReactNode }
export interface DataTableProps { caption?: string; columns: { key: string; label: string; numeric?: boolean }[]; rows: Record<string, React.ReactNode>[] }
export interface StatTileProps { label: string; value: string; note?: string }
export interface BarChartProps { title: string; items: { label: string; value: number; display?: string; tone?: 'notice' | 'neutral' }[]; max?: number; source?: string }
export interface NoticeProps { tone?: 'info' | 'success' | 'warning' | 'danger'; title: string; children: React.ReactNode }
export interface EmptyStateProps { title: string; children: React.ReactNode; action?: React.ReactNode }
export interface LoadingRowsProps { label: string; rows?: number }
export interface TabsProps { label: string; items: { id: string; label: string }[]; value: string; onChange?: (id: string) => void }
