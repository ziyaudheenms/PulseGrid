import { source_scope } from "./source";

interface ArticleMetaData {
    id?: string;
    category: string;
    title: string;
    body: string;
    url: string;
    genunity_score?: number;
    mattr?: number;
    ranking_depth_score?: number;
    unique_concepts: number;
    total_concepts: number;
    quantity_count: number;
    entity_count: number;
    created_at: string;
    updated_at: string;
}

export interface FinalCollectionListItem {
    id?: string;
    cluster_id: number;
    collection_title?: string;
    category: source_scope;
    article_no: number;
    created_at: string;
    updated_at: string;
    best_article_id?: string;
    final_collection_score: number;
    popularity_factor: number;
    quality_factor: number;
    unified_summary: string;
    article_ids: string[];
    articles: ArticleMetaData[] | null;
    chatPrompt: string;
    shared_facts: string[];
    dissimilarities: (string | { difference_topic?: string; how_sources_report_it?: string })[];
}

