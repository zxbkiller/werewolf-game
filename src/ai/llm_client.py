import os
import logging
from typing import Optional

from src.logging_config import get_logger

# 创建模块日志器
logger = get_logger(__name__)

# 延迟导入 langchain_openai，只在非 mock 模式下导入
_llm_module = None


def _get_llm_module():
    global _llm_module
    if _llm_module is None:
        from langchain_openai import ChatOpenAI
        from langchain_core.messages import HumanMessage, SystemMessage
        _llm_module = {
            'ChatOpenAI': ChatOpenAI,
            'HumanMessage': HumanMessage,
            'SystemMessage': SystemMessage
        }
    return _llm_module


class LLMClient:
    """LLM 客户端封装"""

    def __init__(self, api_key: Optional[str] = None, model: str = "deepseek-v3.2", mock: bool = False):
        """
        初始化 LLM 客户端

        Args:
            api_key: DashScope API Key，默认从环境变量获取
            model: 模型名称，默认 deepseek-chat
            mock: 是否使用 mock 模式（用于测试）
        """
        self.mock = mock
        self.model = model

        if mock:
            self.api_key = "mock-api-key"
            return

        self.api_key = api_key or os.getenv("DASHSCOPE_API_KEY")
        if not self.api_key:
            raise ValueError("需要设置 DASHSCOPE_API_KEY 环境变量或传入 api_key 参数")

        # 使用 DashScope 的 OpenAI 兼容 API
        lm = _get_llm_module()
        self.llm = lm['ChatOpenAI'](
            model=model,
            api_key=self.api_key,
            base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
            temperature=0.8,
        )

    def generate_response(
            self,
            system_prompt: str,
            user_prompt: str,
            max_tokens: int = 500
    ) -> str:
        """
        生成回复

        Args:
            system_prompt: 系统提示
            user_prompt: 用户提示
            max_tokens: 最大 token 数

        Returns:
            模型生成的回复
        """
        if self.mock:
            return self._mock_response(system_prompt, user_prompt)

        lm = _get_llm_module()
        messages = [
            lm['SystemMessage'](content=system_prompt),
            lm['HumanMessage'](content=user_prompt)
        ]

        logger.debug("=" * 60)
        logger.debug(f"[LLM Request] model={self.model}")
        logger.debug(f"[LLM Request] system_prompt:\n{system_prompt}")
        logger.debug(f"[LLM Request] user_prompt:\n{user_prompt}")
        logger.debug("=" * 60)

        response = self.llm.invoke(messages)

        logger.debug("=" * 60)
        logger.debug(f"[LLM Response] content:\n{response.content}")
        logger.debug("=" * 60)

        return response.content

    def generate_speech(
            self,
            player_context: str,
            game_context: str,
            personality_context: str
    ) -> str:
        """
        生成玩家发言

        Args:
            player_context: 玩家背景（角色、能力等）
            game_context: 游戏上下文（发言历史等）
            personality_context: 性格背景

        Returns:
            生成的发言
        """
        if self.mock:
            return self._mock_speech(player_context, game_context, personality_context)

        system_prompt = f"""你是一个狼人杀游戏的玩家。你的发言必须符合你的角色和性格。
不要暴露自己的真实身份（除非你是狼人且需要与队友协调）。
{personality_context}"""

        user_prompt = f"""{player_context}

游戏上下文:
{game_context}

请根据你的角色和性格，发表一轮发言:"""

        return self.generate_response(system_prompt, user_prompt)

    def generate_decision(
            self,
            decision_context: str,
            options: list,
            decision_type: str = "select"
    ) -> str:
        """
        生成决策

        Args:
            decision_context: 决策上下文
            options: 可选选项列表
            decision_type: 决策类型

        Returns:
            生成的决策
        """
        if self.mock:
            return self._mock_decision(decision_context, options, decision_type)

        system_prompt = f"""你正在进行狼人杀游戏的{decision_type}决策。
请根据你的角色、游戏局势和性格做出最优决策。
直接输出你的选择，不要输出其他内容。"""

        options_text = "\n".join([f"- {opt}" for opt in options])
        user_prompt = f"""{decision_context}

可选选项:
{options_text}

请做出选择:"""

        return self.generate_response(system_prompt, user_prompt)

    def _mock_response(self, system_prompt: str, user_prompt: str) -> str:
        """Mock 模式下的回复"""
        return "[Mock 回复] 这是一个测试回复"

    def _mock_speech(self, player_context: str, game_context: str, personality_context: str) -> str:
        """Mock 模式下的发言"""
        return "[Mock 发言] 我认为应该先观察一下局势..."

    def _mock_decision(self, decision_context: str, options: list, decision_type: str) -> str:
        """Mock 模式下的决策"""
        if options:
            return options[0]
        return "option1"
