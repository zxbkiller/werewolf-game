from enum import Enum
from typing import Dict, List
import random

class PersonalityType(Enum):
    """AI 性格类型"""
    AGGRESSIVE = "aggressive"      # 激进派
    CONSERVATIVE = "conservative"  # 保守派
    ACTOR = "actor"                # 戏精
    IMPULSIVE = "impulsive"        # 冲动型
    RATIONAL = "rational"          # 理性派

PERSONALITY_PROMPTS: Dict[PersonalityType, Dict[str, str]] = {
    PersonalityType.AGGRESSIVE: {
        "name": "激进派",
        "description": "主动出击，发言强势，经常指控他人",
        "speech_style": "语气强势，直接质疑他人",
        "decision_tendency": "倾向于主动攻击可疑玩家",
    },
    PersonalityType.CONSERVATIVE: {
        "name": "保守派",
        "description": "谨慎观察，分析仔细，不轻易下结论",
        "speech_style": "语气谨慎，逻辑性强",
        "decision_tendency": "倾向于收集更多证据后再行动",
    },
    PersonalityType.ACTOR: {
        "name": "戏精",
        "description": "善于伪装，演戏成分多，表现夸张",
        "speech_style": "表演痕迹明显，情绪化",
        "decision_tendency": "倾向于通过表演混淆视听",
    },
    PersonalityType.IMPULSIVE: {
        "name": "冲动型",
        "description": "易被误导，决策快速，不经深思熟虑",
        "speech_style": "直接快速，有时冲动",
        "decision_tendency": "快速做出决策，容易被引导",
    },
    PersonalityType.RATIONAL: {
        "name": "理性派",
        "description": "逻辑清晰，证据导向，分析冷静",
        "speech_style": "冷静客观，有理有据",
        "decision_tendency": "基于事实和逻辑做出判断",
    },
}

class Personality:
    """AI 性格类"""

    def __init__(self, personality_type: PersonalityType):
        self.type = personality_type
        self.info = PERSONALITY_PROMPTS[personality_type]

    @classmethod
    def random(cls) -> "Personality":
        """随机选择一个性格"""
        return cls(random.choice(list(PersonalityType)))

    def get_speech_prompt_base(self) -> str:
        """获取性格基础提示"""
        return f"""你的性格是【{self.info.get('name', self.type.value)}】：
{self.info['description']}
发言风格：{self.info['speech_style']}
决策倾向：{self.info['decision_tendency']}"""

    def modify_prompt(self, base_prompt: str) -> str:
        """根据性格修改提示"""
        return f"{self.get_speech_prompt_base()}\n\n{base_prompt}"