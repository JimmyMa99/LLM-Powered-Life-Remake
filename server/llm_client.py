"""
LLM客户端模块，负责与LLM API交互
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from openai import OpenAI
from config.llm_config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL

class LLMClient:
    def __init__(self):
        self.client = OpenAI(
            api_key=LLM_API_KEY,
            base_url=LLM_BASE_URL,
        )
        self.model = LLM_MODEL
    
    def generate_response(self, messages):
        """
        向LLM发送请求并获取响应
        
        Args:
            messages: 消息列表，包含角色和内容
            
        Returns:
            str: LLM的响应内容
        """
        try:
            chat_rsp = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
            )
            
            return chat_rsp.choices[0].message.content
        except Exception as e:
            print(f"LLM API调用出错: {e}")
            return None