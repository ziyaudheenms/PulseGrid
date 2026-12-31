#this schema file is used to handle the validation and serialization for the source add endpoint which is accessible only by the
# admin
from enum import Enum
from datetime import datetime, timezone

from typing import Annotated, Optional, Any
from bson import ObjectId
from pydantic import BaseModel, BeforeValidator, Field, ConfigDict

class SourceScope(str, Enum):
    TECHNICAL = 'Technical'
    SPORTS = 'Sports'
    CINEMA = 'Cinema'
    GAMING = 'Gaming'

class ScopeCreate(BaseModel):
    scopes: list[Any] | str

PyObjectId = Annotated[str, BeforeValidator(str)]

#this will the validator shema for the input data for the source add endpoint
class SourceSchema(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    source_name: str = Field(...)
    source_type: str = Field(...) #can include 'International' or 'National'
    nationality: str | None = Field(None) #will be considered if the type is 'National'
    source_url: str
    source_scope: str
    crawl_pattern: str
    #why lambda? -> datetime.now(timezone.utc) takes an argument (timezone.utc), but default_factory requires a callable that takes zero arguments. Using lambda bridges this gap.
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))  #timezone.utc is used so in order to get the geographical data along with the timestamp
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

#this is used to serialize the BJSON formatted responce of the source get endpoint
class SourceResponceSchema(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    source_name: str
    source_type: str  #can include 'International' or 'National'
    nationality: str | None = Field(None) #will be considered if the type is 'National'
    source_url: str
    source_scope: str
    crawl_pattern: str
    created_at: datetime | None = Field(None)
    updated_at: datetime | None = Field(None)

    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
        json_schema_extra={
            "example": {
                        "_id": "507f1f77bcf86cd799439011",
                        "source_name": "TechCrunch",
                        "source_type": "International",
                        "nationality": "USA",
                        "source_url": "https://techcrunch.com",
                        "source_scope": "Technical",
                        "crawl_pattern": "https://techcrunch.com/feed/",
                        "created_at": "2024-01-15T10:30:00Z",
                        "updated_at": "2024-01-15T10:30:00Z",
                }
        }
    )

#this class is used when creating bulk sources whcih returns there respective ids.
class SourceIds(BaseModel):
    inserted_ids: list[str]

#used to serialize the collection of sources returned by the source get endpoint
class SourceCollection(BaseModel):
    sources: list[SourceResponceSchema]

#used to serialize the collection of the crawled sources with the no of articles to be crawled and there counts.
class CrawlObjectSchema(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    source_id: str
    category: str
    no_of_urls: int  #can include 'International' or 'National'
    article_urls: list[str] #will contain the list of all the urls that are to be fetched for scrapping.
    created_at: datetime | None = Field(None)
    updated_at: datetime | None = Field(None)

    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
        json_schema_extra={
            "example": {
                        "_id": "507f1f77bcf86cd799439012",
                        "source_id": "507f1f77bcf86cd799439011",
                        "category": "Technical",
                        "no_of_urls": 5,
                        "article_urls": ["https://techcrunch.com/article1", "https://techcrunch.com/article2"],
                        "created_at": "2024-01-15T10:30:00Z",
                        "updated_at": "2024-01-15T10:30:00Z",
                }
        }
    )

class ArticleMetaData(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    crawl_object_id: Optional[PyObjectId] = Field(alias="crawl_object_id", default=None)  #the forieng key reference for the url from which this article content has been generated.
    category: str
    title:  str = Field(...)
    body: str = Field(...)
    url :  str = Field(...)
    embedding: list[float] | None = Field(
      default=None, description="Optional vector embedding of the text"
    )
    genunity_score: float | None = Field(
      default=None, description="Similarity-based genuinity score for the article"
    )
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))  #timezone.utc is used so in order to get the geographical data along with the timestamp
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    status: str | None = Field(default=None, description="Used to track the current stage.")
    """
    status ---->   'pending' 'Embedded' 'classified' 'summarisez'  
    """

    model_config = ConfigDict(
           populate_by_name=True,
           arbitrary_types_allowed=True,
           json_schema_extra={
               "example": {
                           "_id": "507f1f77bcf86cd799439012",
                           "crawl_object_id": "507f1f77bcf86cd799439011",
                           "category": "Technical",
                           "title": "XYZ company raised a fund margin of 500Millions",
                           "body": "kjnfjnf skjfberhfuier sdkjflerfiuerfbkd vsjkdfbsdjfioa  vjsdfoawebfohesouv  ;sjdf;uesfhisnf;JHFSV JFBWEFHIUWN",
                           "url": "https://techcrunch.com/article1",
                           "status" : "waiting for embedding",
                           "created_at": "2024-01-15T10:30:00Z",
                           "updated_at": "2024-01-15T10:30:00Z",
                   }
           }
       )





class ResponseArticleMetaData(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    category: str
    title:  str = Field(...)
    body: str = Field(...)
    url :  str = Field(...)
    genunity_score: float | None = Field(
      default=None, description="Similarity-based genuineness score for the article"
    )
    mattr: float | None = Field(
          default=None, description="Moving-average type-token ratio for lexical diversity"
        )
    ranking_depth_score: float | None = Field(
          default=None, description="Score representing the depth of the article's ranking"
        )
    unique_concepts: int  = Field(
          default=0, description="Number of distinct concepts identified in the article"
        )
    total_concepts: int  = Field(
              default=0, description="Total number of concept occurrences identified in the article"
            )
    quantity_count: int  = Field(
                      default=0, description="Number of quantity expressions found in the article"
                    )
    entity_count: int  = Field(
                          default=0, description="Number of named entities found in the article"
                        )
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))  #timezone.utc is used so in order to get the geographical data along with the timestamp
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    

class ResponseArticleMetaDataForBroker(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    category: str
    title:  str = Field(...)
    url :  str = Field(...)
    genunity_score: float | None = Field(
      default=None, description="Similarity-based genuineness score for the article"
    )
    mattr: float | None = Field(
          default=None, description="Moving-average type-token ratio for lexical diversity"
        )
    ranking_depth_score: float | None = Field(
          default=None, description="Score representing the depth of the article's ranking"
        )
    unique_concepts: int  = Field(
          default=0, description="Number of distinct concepts identified in the article"
        )
    total_concepts: int  = Field(
              default=0, description="Total number of concept occurrences identified in the article"
            )
    quantity_count: int  = Field(
                      default=0, description="Number of quantity expressions found in the article"
                    )
    entity_count: int  = Field(
                          default=0, description="Number of named entities found in the article"
                        )
    
class DissimilaritiesSchema(BaseModel):
    difference_topic: str
    how_sources_report_it: str

class FinalCollectionData(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    cluster_id: int
    category: str
    article_no: int
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))  #timezone.utc is used so in order to get the geographical data along with the timestamp
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    best_article_id: Optional[PyObjectId] = Field(None)
    collection_title: str | None = None
    final_collection_score: float
    popularity_factor: float
    quality_factor: float
    unified_summary: str
    article_ids: list[PyObjectId] = Field(default_factory=list)
    dissimilarities: list[DissimilaritiesSchema] = Field(default_factory=list)
    shared_facts: list[str] = Field(default_factory=list)
    chatPrompt: str
    articles: list[ResponseArticleMetaData] | None = Field(default_factory=list)  #used to store the list of articles that are part of this collection, this will be used to display the articles in the frontend.

    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
    )


class FinalCollectionDataForBroker(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    cluster_id: int
    category: str
    article_no: int
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))  #timezone.utc is used so in order to get the geographical data along with the timestamp
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    best_article_id: Optional[PyObjectId] = Field(None)
    collection_title: str | None = None
    final_collection_score: float
    popularity_factor: float
    quality_factor: float
    unified_summary: str
    article_ids: list[PyObjectId] = Field(default_factory=list)
    dissimilarities: list[DissimilaritiesSchema] = Field(default_factory=list)
    shared_facts: list[str] = Field(default_factory=list)
    chatPrompt: str
    articles: list[ResponseArticleMetaDataForBroker] | None = Field(default_factory=list)  #used to store the list of articles that are part of this collection, this will be used to display the articles in the frontend.

    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
    )


class FinalCollectionListItem(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    cluster_id: int
    collection_title: str | None = None
    category: str
    article_no: int
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    final_collection_score: float
    popularity_factor: float
    quality_factor: float
    unified_summary: str

    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
    )
    
class FinalOut(BaseModel):
    """
    Isn used to cover up the final out with the cursor for next batch
    """
    last_cursor: str | None 
    final_out_data: list[FinalCollectionListItem] = Field(default_factory=list)

class PipeLineError(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    current_step: str
    pipeline_error: str
    source_url: str | None = None
    object_id: Optional[PyObjectId] = None
    article_title: str | None = None
    is_collection_error: bool = False

    model_config = ConfigDict(
        populate_by_name=True,
        arbitrary_types_allowed=True,
    )
