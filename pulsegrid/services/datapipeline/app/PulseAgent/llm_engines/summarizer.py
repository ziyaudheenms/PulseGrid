"""
Here we will  be having the llm engine for the summarization of collections with less than 3 articles collection.
"""


from google import genai
from dataclasses import dataclass #thisis used to create a datatype like thing for request responce body for type safty

#importing all the require prompt templatesss.
from task_prompts.multi_agent_summarizer import find_similarity_prompt, find_ultimate_summary_prompt, find_dissimilarities_prompt
from system_prompts.summarizer import pulse_summarize_agent_prompt
from task_prompts.single_agent_summarizer import single_agent_summarizer_task_spec_prompt      


@dataclass(frozen=True)
class AgentEngine:
    """
        dataclass that is used for modelling the request respnce data models for the tytpe safety and the validation purposes
    """
    client: genai.Client
    model: str 
    system_prompt: str
    temperature: float = 0.3


genai_client = genai.Client()

single_agent_sys_prompt = pulse_summarize_agent_prompt(single_agent_summarizer_task_spec_prompt())
multi_agent_similarity_sys_prompt = pulse_summarize_agent_prompt(find_similarity_prompt())
multi_agent_dissimilarity_sys_prompt = pulse_summarize_agent_prompt(find_dissimilarities_prompt())
multi_agent_ultimate_summary_sys_prompt = pulse_summarize_agent_prompt(find_ultimate_summary_prompt())

single_agent_engine = AgentEngine(
    client= genai_client,
    model="genai-3.5-turbo",
    system_prompt=single_agent_sys_prompt
)

multi_agent_similarity_engine = AgentEngine(
    client= genai_client,
    model="genai-3.5-turbo",
    system_prompt=multi_agent_similarity_sys_prompt
)

multi_agent_dissimilarity_engine = AgentEngine(
    client= genai_client,
    model="genai-3.5-turbo",
    system_prompt=multi_agent_dissimilarity_sys_prompt
)

multi_agent_ultimate_summary_engine = AgentEngine(
    client= genai_client,
    model="genai-3.5-turbo",
    system_prompt=multi_agent_ultimate_summary_sys_prompt
)