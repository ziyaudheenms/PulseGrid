import os
from bullmq import FlowProducer

"""
FLOW PRODUCER

this is a method that which is used in the bullmq thorugh which we can initialte a sequence
of steps or task , the very top will be the parent that which will be executed at the very end
with nestted children, the very bottom one will be executed first and it goes up that way.

"""
async def enqueue_datapipeline_flow() -> str | None:

    flow_producer = FlowProducer(
    redisOpts={
        "host": os.getenv("UPSTASH_REDIS_HOST"),
        "port": int(os.getenv("UPSTASH_REDIS_PORT", "6379")),
        "password": os.getenv("UPSTASH_REDIS_PASSWORD"),
    }
)

    flow = await flow_producer.add({
        "name": "implement_summarization",
        "queueName": "data_pipeline",
        "data": {"stageLabel": "summarizing collections"},
        "children": [
            {
                "name": "implement_ranking",
                "queueName": "data_pipeline",
                "data": {"stageLabel": "ranking collections"},
                "children": [
                    {
                        "name": "implement_depth_analysis",
                        "queueName": "data_pipeline",
                        "data": {"stageLabel": "depth analysis"},
                        "children": [
                            {
                                "name": "implement_clickbait",
                                "queueName": "data_pipeline",
                                "data": {"stageLabel": "clickbait genunity analysis"},
                                "children": [
                                    {
                                        "name": "implement_classification",
                                        "queueName": "data_pipeline",
                                        "data": {"stageLabel": "classification"},
                                        "children": [
                                            {
                                                "name": "implement_embedding",
                                                "queueName": "data_pipeline",
                                                "data": {"stageLabel": "embedding articles"},
                                                "children": [
                                                    {
                                                        "name": "implement_scrapper",
                                                        "queueName": "data_pipeline",
                                                        "data": {"stageLabel": "scraping articles"},
                                                        "children": [
                                                            {
                                                                "name": "implement_crawler",
                                                                "queueName": "data_pipeline",
                                                                "data": {"stageLabel": "crawling sources"},
                                                            },
                                                        ],
                                                    },
                                                ],
                                            },
                                        ],
                                    },
                                ],
                            },
                        ],
                    },
                ],
            },
        ],
    })


    #used to get the ID of the main parent task ---> 'implement_summarization'
    root_job_id = getattr(getattr(flow, "job", None), "id", None) or (
        flow.get("job", {}).get("id") if isinstance(flow, dict) else None
    )
    return root_job_id