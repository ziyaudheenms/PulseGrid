# """Compare sample articles with Google Gemini and print shared facts/differences."""

# import os
# from dotenv import load_dotenv
# from google import genai
# from google.genai import types
# from pydantic import BaseModel, Field


# load_dotenv()
# class ArticleDifference(BaseModel):
# 	difference_topic: str = Field(description="Short label for the comparison topic.")
# 	how_sources_report_it: str = Field(
# 		description="Explain how the articles differ, preserving source attribution."
# 	)


# class ArticleComparison(BaseModel):
# 	shared_facts: list[str] = Field(
# 		description="Facts supported by at least two articles; use an empty list if none."
# 	)
# 	dissimilarities: list[ArticleDifference] = Field(
# 		description="Material differences in reporting; do not treat silence as disagreement."
# 	)


# ARTICLES = [
# 	{
# 		"source": "The Ledger",
# 		"title": "Northstar Exchange pauses withdrawals after $45 million wallet breach",
# 		"body": (
# 			"Northstar Exchange said it paused withdrawals on Tuesday after attackers "
# 			"removed approximately $45 million from several hot wallets. The company "
# 			"said customer balances remain recorded and it is investigating the breach."
# 		),
# 	},
# 	{
# 		"source": "Market Watcher",
# 		"title": "Bridge contracts linked to Northstar's $45 million crypto theft",
# 		"body": (
# 			"Blockchain analysts traced about $45 million in stolen assets to a bridge "
# 			"connected with Northstar Exchange. Singapore police have opened an inquiry. "
# 			"Northstar has not said when withdrawals will resume."
# 		),
# 	},
# 	{
# 		"source": "Global Finance Daily",
# 		"title": "European regulators propose tougher custody audits for exchanges",
# 		"body": (
# 			"A proposal published Wednesday would require crypto exchanges operating "
# 			"in Europe to undergo more frequent custody audits. Regulators cited recent "
# 			"security incidents but did not name Northstar Exchange."
# 		),
# 	},
# ]


# def build_prompt(articles: list[dict[str, str]]) -> str:
# 	article_text = "\n\n".join(
# 		f"Source: {article['source']}\n"
# 		f"Title: {article['title']}\n"
# 		f"Article: {article['body']}"
# 		for article in articles
# 	)
# 	return (
# 		"Compare these news articles. In shared_facts, include only claims supported "
# 		"by at least two articles and name the supporting sources. In dissimilarities, "
# 		"describe material differences in detail and preserve which source reports "
# 		"each claim. Do not infer that a source disagrees just because it omits a detail. "
# 		"Return empty lists when there are no supported findings.\n\n"
# 		f"{article_text}"
# 	)


# def main() -> None:
	
# 	client = genai.Client()
# 	response = client.models.generate_content(
# 		model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
# 		contents=build_prompt(ARTICLES),
# 		config=types.GenerateContentConfig(
# 			temperature=0.2,
# 			response_mime_type="application/json",
# 			response_schema=ArticleComparison,
# 		),
# 	)

# 	if response.parsed is None:
# 		raise RuntimeError("Gemini returned no structured article comparison.")

# 	print(response.parsed.model_dump_json(indent=2))


# if __name__ == "__main__":
# 	main()

