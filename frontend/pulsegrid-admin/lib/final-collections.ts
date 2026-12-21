export type Article = {
  _id?: string
  title: string
  url: string
  body?: string
}

export type FinalCollection = {
  _id?: string
  cluster_id: number
  category: string
  article_no: number
  created_at?: string
  updated_at?: string
  final_collection_score: number
  popularity_factor: number
  quality_factor: number
  unified_summary: string
  shared_facts: string[]
  article_details: Article[]
}

export const previewCollections: FinalCollection[] = [
  {
    cluster_id: 101,
    category: "Sample scope 1",
    article_no: 3,
    created_at: "2026-12-10T09:30:00Z",
    final_collection_score: 0.92,
    popularity_factor: 0.84,
    quality_factor: 0.95,
    unified_summary:
      "Preview summary showing how related technology coverage will appear as a finalized collection.",
    shared_facts: [
      "Multiple sources covered the same product announcement.",
      "The sample collection combines three related articles.",
    ],
    article_details: [
      { title: "Sample technology report", url: "" },
      { title: "Sample product announcement", url: "" },
      { title: "Sample industry analysis", url: "" },
    ],
  },
  {
    cluster_id: 102,
    category: "Sample scope 2",
    article_no: 2,
    created_at: "2026-12-09T14:15:00Z",
    final_collection_score: 0.87,
    popularity_factor: 0.9,
    quality_factor: 0.82,
    unified_summary:
      "Preview summary showing how coverage from different outlets is grouped into one story.",
    shared_facts: ["Two sample outlets reported on the same event."],
    article_details: [
      { title: "Sample match report", url: "" },
      { title: "Sample tournament update", url: "" },
    ],
  },
]