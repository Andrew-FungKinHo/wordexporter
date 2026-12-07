// Mirrors backend/app/models.py (Pydantic). In production this would be generated from OpenAPI.
import type { JSONContent } from "@tiptap/react";
export type PMDoc = JSONContent & { type: "doc" };

export interface Party { name: string | null; contact: string | null; address: string | null }
export interface Phase {
  id: string; name: string; scope: PMDoc; fee: number | null;
  quantity: number | null; unit_rate: number | null; included: boolean;
}
export interface Consultant { discipline: string; firm: string | null; fee: number | null }
export interface CostLine { division: string; description: string; cost: number | null }
export interface Markups {
  general_conditions_pct: number; overhead_profit_pct: number; contingency_pct: number; bond_pct: number;
}
export interface Estimate { lines: CostLine[]; markups: Markups; exclusions: string[]; alternates: CostLine[] }
export interface AdditionalService { number: string | null; description: PMDoc; items: Consultant[] }

export interface Project {
  id: string; name: string; number: string | null; address: string | null; date: string | null;
  description: string | null; client: Party; prepared_by: Party; phases: Phase[];
  consultants: Consultant[]; admin_fee_pct: number | null; terms: string[];
  asa: AdditionalService | null; estimate: Estimate | null; updated_at: string | null;
}

export type DocumentType = "fee_proposal" | "asa" | "bid_proposal";
export const DOCUMENT_TYPES: { value: DocumentType; label: string; hint: string }[] = [
  { value: "fee_proposal", label: "Fee Proposal", hint: "Scopes, fees, consultants, terms" },
  { value: "asa", label: "ASA", hint: "Additional Services Authorization" },
  { value: "bid_proposal", label: "Bid Proposal", hint: "GC lump-sum bid by CSI division" },
];
