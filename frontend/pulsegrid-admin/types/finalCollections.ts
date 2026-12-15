import { source_scope } from "./source";

export interface FinalCollectionListItem {
    id?: string;
    cluster_id: number;
    category: source_scope;
    article_no: number;
    created_at: string;
    final_collection_score: number;
    popularity_factor: number;
    quality_factor: number;
    unified_summary: string;
    collection_title:string
}
    