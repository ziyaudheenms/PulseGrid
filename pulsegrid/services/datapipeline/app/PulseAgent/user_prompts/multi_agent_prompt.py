"""User-prompt templates for multi-agent article comparison and summarization."""


#this multi agent comparison prompt cann be used for both the similarity and the dissiamilarity analysis.
def multi_agent_comparison_user_prompt(
    category_details: str,
    articles_details: str,
) -> str:
    return f"""Category Details:
{category_details}

Source Articles:
{articles_details}

Stage: source comparison only. Complete the requested similarity or dissimilarity
analysis across the supplied articles. Do not generate a summary in this stage.
"""


def multi_agent_article_details_user_prompt(
    category_details: str,
    articles_details: str,
    similarities: str,
    dissimilarities: str,
) -> str:
    return f"""Category Details:
{category_details}

Source Articles:
{articles_details}

Completed Similarity Analysis:
{similarities}

Completed Dissimilarity Analysis:
{dissimilarities}

Stage: per-article specification extraction. Analyze every supplied article in the
collection and return one specification per article in input order. Verify the supplied
comparison findings against the article text; use them to identify each article's unique
contributions and notable omissions, but do not treat them as unquestionable facts.
"""


def multi_agent_summary_user_prompt(
    category_details: str,
    articles_details: str,
    similarities: str,
    dissimilarities: str,
) -> str:
    return f"""Category Details:
{category_details}

Source Articles:
{articles_details}

Completed Similarity Analysis:
{similarities}

Completed Dissimilarity Analysis:
{dissimilarities}

Stage: final summary. These comparison analyses were completed first; verify their
findings against the source articles, then generate the summary.
"""
