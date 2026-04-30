from typing import Dict, Any
from openai import OpenAI
from config import OPENAI_API_KEY, MODEL_NAME, DEMO_MODE


def estimate_tokens(text: str) -> int:
    return max(1, len(text) // 2)


class LLMClient:
    def __init__(self):
        self.demo_mode = DEMO_MODE or not OPENAI_API_KEY
        self.client = None if self.demo_mode else OpenAI(api_key=OPENAI_API_KEY)

    def complete(self, system_prompt: str, user_prompt: str) -> str:
        if self.demo_mode:
            return self._demo_response(system_prompt, user_prompt)

        response = self.client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.4,
        )
        return response.choices[0].message.content

    def _demo_response(self, system_prompt: str, user_prompt: str) -> str:
        return (
            "[DEMO 模式输出]\n"
            f"Agent角色：{system_prompt[:100]}\n\n"
            "结构化结果：\n"
            f"{user_prompt[:900]}"
        )


class TaskUnderstandingAgent:
    name = "Task Understanding Agent"

    def __init__(self, llm: LLMClient):
        self.llm = llm

    def run(self, task: str, business_context: str) -> Dict[str, Any]:
        prompt = f"""
任务：{task}
业务背景：{business_context}

请输出：
1. 用户真实目标
2. 目标受众
3. 核心痛点
4. 需要完成的子任务列表
"""
        output = self.llm.complete(
            "你是任务理解 Agent，负责把模糊业务需求拆解成清晰、可执行的任务链。",
            prompt,
        )
        return {"agent": self.name, "output": output}


class KnowledgeRetrievalAgent:
    name = "Knowledge Retrieval Agent"

    def __init__(self, llm: LLMClient):
        self.llm = llm

    def run(self, task_analysis: str, business_context: str) -> Dict[str, Any]:
        prompt = f"""
任务分析：
{task_analysis}

业务背景：
{business_context}

请模拟检索内部知识库和业务资料，输出：
1. 产品卖点
2. 用户常见异议
3. 差异化角度
4. 转化证据点
"""
        output = self.llm.complete(
            "你是知识检索 Agent，负责从业务背景、产品资料和行业经验中提取可用信息。",
            prompt,
        )
        return {"agent": self.name, "output": output}


class ContentGenerationAgent:
    name = "Content Generation Agent"

    def __init__(self, llm: LLMClient):
        self.llm = llm

    def run(self, task: str, task_analysis: str, knowledge: str) -> Dict[str, Any]:
        prompt = f"""
原始任务：
{task}

任务分析：
{task_analysis}

检索到的知识：
{knowledge}

请生成最终交付内容，要求结构清晰、能直接用于业务场景、体现转化逻辑。
"""
        output = self.llm.complete(
            "你是内容生成 Agent，负责根据任务拆解和知识检索结果生成高质量业务内容。",
            prompt,
        )
        return {"agent": self.name, "output": output}


class EvaluationAgent:
    name = "Evaluation Agent"

    def __init__(self, llm: LLMClient):
        self.llm = llm

    def run(self, generated_content: str) -> Dict[str, Any]:
        prompt = f"""
待评估内容：
{generated_content}

请从目标匹配度、表达清晰度、转化能力、可执行性四个维度评分，并给出满分100的综合评分。
"""
        output = self.llm.complete(
            "你是结果评估 Agent，负责对生成内容做质量检查、打分和改进建议。",
            prompt,
        )
        return {"agent": self.name, "output": output}


class AgentWorkflow:
    def __init__(self):
        self.llm = LLMClient()
        self.task_agent = TaskUnderstandingAgent(self.llm)
        self.knowledge_agent = KnowledgeRetrievalAgent(self.llm)
        self.content_agent = ContentGenerationAgent(self.llm)
        self.evaluation_agent = EvaluationAgent(self.llm)

    def run(self, task: str, business_context: str) -> Dict[str, Any]:
        step1 = self.task_agent.run(task, business_context)
        step2 = self.knowledge_agent.run(step1["output"], business_context)
        step3 = self.content_agent.run(task, step1["output"], step2["output"])
        step4 = self.evaluation_agent.run(step3["output"])

        all_text = task + business_context + step1["output"] + step2["output"] + step3["output"] + step4["output"]

        return {
            "workflow": [step1, step2, step3, step4],
            "final_content": step3["output"],
            "evaluation": step4["output"],
            "tokens_estimated": estimate_tokens(all_text),
            "demo_mode": self.llm.demo_mode,
        }
