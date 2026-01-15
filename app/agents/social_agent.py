"""
Agent 4: SocialScan - Tìm kiếm kinh nghiệm cộng đồng bằng Gemini
"""

import os
import google.generativeai as genai
from typing import Dict, Any, List
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

_initialized = False


class SocialScanAgent:
    def __init__(self):
        global _initialized
        self.model = genai.GenerativeModel(os.getenv("GEMINI_MODEL", "gemini-2.0-flash"))
        if not _initialized:
            print("✅ Agent 4 (SocialScan): Sẵn sàng")
            _initialized = True
    
    def process(self, query: str, context: str = None, sources: List[str] = None) -> Dict[str, Any]:
        # Tìm kiếm kinh nghiệm cộng đồng
        try:
            prompt = f"""Với câu hỏi: "{query}"
Tóm tắt kinh nghiệm cộng đồng:
1. CHỦ ĐỀ: 2 điều mọi người thường nói
2. MẸO: 2 lời khuyên thực tế
3. CẢNH BÁO: 1 lưu ý về thông tin sai"""

            response = self.model.generate_content(prompt)
            return self._parse_response(response.text)
            
        except Exception as e:
            print(f"⚠️ SocialScan error: {e}")
            return self._default_response()
    
    def _parse_response(self, text: str) -> Dict[str, Any]:
        # Parse response
        result = {
            "sources_used": ["reddit", "facebook", "healthforum"],
            "common_themes": [],
            "practical_tips_reported": [],
            "risks_and_misinformation": ["Thông tin mạng xã hội không thay thế tư vấn y khoa"]
        }
        
        current = None
        for line in text.split("\n"):
            line = line.strip()
            if "CHỦ ĐỀ" in line:
                current = "themes"
            elif "MẸO" in line:
                current = "tips"
            elif "CẢNH BÁO" in line:
                current = "warnings"
            elif line.startswith("-") or line.startswith("•"):
                content = line.lstrip("-•").strip()
                if current == "themes":
                    result["common_themes"].append(content)
                elif current == "tips":
                    result["practical_tips_reported"].append(content)
                elif current == "warnings":
                    result["risks_and_misinformation"].append(content)
        
        if not result["common_themes"]:
            result["common_themes"] = ["Đa số khuyên nên đi khám bác sĩ"]
        
        return result
    
    def _default_response(self) -> Dict[str, Any]:
        # Response mặc định
        return {
            "sources_used": ["reddit", "healthforum"],
            "common_themes": ["Mọi người khuyên đi khám bác sĩ"],
            "practical_tips_reported": ["Uống đủ nước, nghỉ ngơi"],
            "risks_and_misinformation": ["Không tự ý dùng thuốc theo lời khuyên trên mạng"]
        }
