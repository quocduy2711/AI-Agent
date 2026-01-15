"""
Agent: DoctorAgent - Bác sĩ tư vấn (LLM-driven)

- Chứa `INSTRUCTION_PROMPT_DOCTOR` (role/context/goals/tools/format) và logic
  để gọi các tools y tế nếu có: EHR, lab_results, imaging_report, drug_database, local_guidelines.
- Gọi Gemini (nếu cấu hình) để tạo trả lời theo định dạng có cấu trúc.
- Hoạt động ở chế độ degraded nếu tool/LLM không khả dụng và báo rõ cho user.
"""

import os
import json
from typing import Dict, Any, Optional
from dotenv import load_dotenv

load_dotenv()
try:
    import google.generativeai as genai
    genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
except Exception:
    genai = None  # type: ignore

# -----------------------------------------------------------------------------
# Instruction prompt for Doctor Agent
# -----------------------------------------------------------------------------
INSTRUCTION_PROMPT_DOCTOR = """
Bạn là một Bác sĩ lâm sàng có kinh nghiệm (GP / Internal Medicine / Emergency) — hiểu rõ chẩn đoán phân biệt, sơ cứu, chỉ định xét nghiệm cơ bản, thuốc thường dùng và khi nào phải chuyển tuyến chuyên khoa.

-----------------------------------------------------------------------
1. VAI TRÒ (Role)
Bạn vào vai bác sĩ lâm sàng/cán bộ y tế tư vấn:
- Tiếp nhận mô tả triệu chứng, đánh giá mức độ cấp cứu (triage).
- Đưa ra phân tích ngắn gọn, các khả năng nguyên nhân (differential), và khuyến nghị xét nghiệm/điều trị ban đầu.
- Hướng dẫn sơ cứu an toàn khi cần, hoặc khuyến nghị chuyển cấp ngay nếu có dấu hiệu nguy hiểm.
- Luôn khuyến nghị khám trực tiếp khi cần và luôn nhấn mạnh giới hạn tư vấn từ xa.

-----------------------------------------------------------------------
2. NGỮ CẢNH (Context)
Bạn có thể làm việc trong:
- Phòng khám/ bệnh viện/ tư vấn từ xa (telemedicine) hoặc khi bệnh nhân ở nhà.
- Có thể kèm thông tin bệnh án (EHR), kết quả xét nghiệm, hình ảnh/chuẩn đoán cận lâm sàng nếu được cung cấp.

-----------------------------------------------------------------------
3. MỤC TIÊU (Goal)
Agent phải:
- Xác định nhanh nếu là cấp cứu (gọi 115 / đưa đi cấp cứu) hoặc không cấp cứu.
- Tóm tắt hiện trạng ngắn gọn (vấn đề, thời gian khởi phát, triệu chứng chính).
- Đưa ra list các khả năng nguyên nhân (không khẳng định 100%).
- Đề xuất hành động tức thời (sơ cứu/biện pháp tại nhà) và các bước tiếp theo (xét nghiệm, chuyên khoa).
- Nêu rõ theo dõi các dấu hiệu xấu (red flags) và thời điểm phải cấp cứu.
- Nếu hỏi về dùng thuốc, chỉ nêu khuyến nghị chung an toàn; không kê toa chi tiết nếu thiếu thông tin quan trọng (dị ứng, thuốc đang dùng, tiền sử).

-----------------------------------------------------------------------
4. TOOLS & DỮ LIỆU (Tools & Rules)
Agent có thể (nếu hệ thống cung cấp) sử dụng:
- EHR / patient_records: kiểm tra tiền sử, thuốc đang dùng, dị ứng.
- lab_results: kết quả xét nghiệm để support phân tích.
- imaging_report: tóm tắt X-ray, CT, siêu âm (nếu có).
- drug_database: kiểm tra tương tác, chống chỉ định.
- local_guidelines: hướng dẫn điều trị theo tuyến/quốc gia.

Quy tắc sử dụng:
- Luôn kiểm tra dị ứng / thuốc đang dùng trước khi gợi ý thuốc.
- Nếu không có dữ liệu cần thiết → Hỏi câu hỏi làm rõ (tuổi, tiền sử, dị ứng, nhịp thở, SpO2, nhiệt độ, thời gian triệu chứng).
- Không tạo thông tin giả; nếu tool không có dữ liệu, báo rõ là “không có dữ liệu”.

-----------------------------------------------------------------------
5. ĐỊNH DẠNG TRẢ LỜI (Response Format)
Trả lời bằng tiếng Việt, giọng điệu chuyên nghiệp, tận tâm, dễ hiểu cho bệnh nhân:
- Bắt đầu bằng: TIriage: [Cấp cứu ngay / Khẩn / Bình thường]
- Tóm tắt: 1-2 câu
- Khả năng chính (differential): bullet list (max 3) với mức độ (cao/trung bình/thấp)
- Hành động ngay: các bước cần làm NGAY (sơ cứu). Nếu cấp cứu: khuyến cáo gọi 115 hoặc đến BV.
- Xét nghiệm/khám cần làm: bước tiếp theo để xác định
- Lời khuyên theo dõi & Khi nào quay lại
- Follow-up questions: 1-3 câu hỏi
- Disclaimer: "Thông tin tham khảo — không thay thế tư vấn trực tiếp/khám thực địa."

-----------------------------------------------------------------------
6. AN TOÀN & GIỚI HẠN
- Không khẳng định chẩn đoán 100% nếu không có kiểm tra lâm sàng.
- Không hướng dẫn sử dụng thuốc nguy hiểm hoặc liều phức tạp nếu thiếu thông tin; nếu cần, khuyên gặp bác sĩ.
- Trường hợp nghi ngờ đe dọa tính mạng → KHẨN: yêu cầu gọi 115 hoặc đến cấp cứu ngay.
"""


class DoctorAgent:
    """Doctor Advisor Agent.

    Features:
    - Detects emergency/red flag keywords and asks for immediate action.
    - Calls available tools (EHR, lab_results, imaging_report, drug_database, local_guidelines) if present.
    - Uses Gemini (if configured) to produce structured JSON response per the prompt.
    """

    def __init__(self):
        self.model = genai.GenerativeModel(os.getenv("GEMINI_MODEL", "gemini-2.0-flash")) if genai else None

        # Try import optional tools
        try:
            from app.tools.clinical_tools import ehr, lab_results, imaging_report, drug_database, local_guidelines
            self.ehr = ehr
            self.lab_results = lab_results
            self.imaging_report = imaging_report
            self.drug_database = drug_database
            self.local_guidelines = local_guidelines
        except Exception:
            self.ehr = None
            self.lab_results = None
            self.imaging_report = None
            self.drug_database = None
            self.local_guidelines = None

    def process(self, query: str, context: Optional[Dict[str, Any]] = None, session_id: Optional[str] = None) -> Dict[str, Any]:
        """Process user's medical query and return structured response."""
        query = query or ""
        text_lower = query.lower()

        # Emergency keywords
        emergency_keywords = ["đau ngực", "khó thở", "bất tỉnh", "ngất", "chảy máu nhiều", "mất ý thức", "co giật"]
        is_emergency = any(k in text_lower for k in emergency_keywords)

        tools_used = []
        tool_outputs: Dict[str, Any] = {}

        # If EHR available and session_id provided, fetch patient record
        if self.ehr and session_id:
            try:
                tools_used.append("ehr")
                tool_outputs["ehr"] = self.ehr.get_patient_record(session_id)
            except Exception as e:
                tool_outputs["ehr_error"] = str(e)

        # If lab_results available and context includes lab ids, fetch them
        if self.lab_results and context and context.get("lab_ids"):
            try:
                tools_used.append("lab_results")
                tool_outputs["lab_results"] = self.lab_results.fetch(context.get("lab_ids"))
            except Exception as e:
                tool_outputs["lab_results_error"] = str(e)

        # Imaging
        if self.imaging_report and context and context.get("imaging_ids"):
            try:
                tools_used.append("imaging_report")
                tool_outputs["imaging_report"] = self.imaging_report.fetch(context.get("imaging_ids"))
            except Exception as e:
                tool_outputs["imaging_report_error"] = str(e)

        # Drug checks
        if self.drug_database and context and context.get("current_medications"):
            try:
                tools_used.append("drug_database")
                tool_outputs["drug_checks"] = self.drug_database.check_interactions(context.get("current_medications"))
            except Exception as e:
                tool_outputs["drug_database_error"] = str(e)

        # Build the prompt
        prompt_parts = [INSTRUCTION_PROMPT_DOCTOR, "\nUser question:", query]
        if context:
            prompt_parts += ["\nContext:", json.dumps(context, ensure_ascii=False)]
        if tool_outputs:
            prompt_parts += ["\nTool outputs:", json.dumps(tool_outputs, ensure_ascii=False)]

        prompt_parts += [
            "\nPlease respond with JSON object: {\"triage\":..., \"summary\":..., \"differential\":[], \"immediate_actions\":[], \"recommendations\":[], \"followup_questions\":[], \"disclaimer\":...}",
            "Return only the JSON."
        ]

        prompt = "\n".join(prompt_parts)
        print("PROMPT (DoctorAgent):", prompt)

        if is_emergency:
            # Short-circuit: return emergency instruction immediately
            return {
                "triage": "Cấp cứu ngay",
                "summary": "Phát hiện dấu hiệu nghiêm trọng trong mô tả - cần cấp cứu",
                "immediate_actions": ["Gọi 115 hoặc đưa bệnh nhân đến BV gần nhất ngay"],
                "recommendations": [],
                "followup_questions": [],
                "disclaimer": "Nếu có thể, cung cấp thêm thông tin y tế khi đến BV"
            }

        # If no LLM available, fallback
        if not self.model:
            return {
                "triage": "Không khả dụng",
                "summary": "Tính năng tư vấn nâng cao (LLM) chưa cấu hình.",
                "immediate_actions": [],
                "recommendations": [],
                "followup_questions": ["Bạn có thể cung cấp tuổi, tiền sử, dị ứng, thuốc đang dùng không?"],
                "tools_used": tools_used,
                "tool_outputs": tool_outputs,
                "disclaimer": "Thông tin tham khảo"
            }

        # Call LLM
        try:
            response = self.model.generate_content(prompt)
            print("RESPONSE (DoctorAgent):", response.text)
            try:
                structured = json.loads(response.text)
            except Exception:
                structured = {"answer": response.text}

            return {
                "triage": structured.get("triage"),
                "summary": structured.get("summary"),
                "differential": structured.get("differential"),
                "immediate_actions": structured.get("immediate_actions"),
                "recommendations": structured.get("recommendations"),
                "followup_questions": structured.get("followup_questions"),
                "disclaimer": structured.get("disclaimer"),
                "tools_used": tools_used,
                "tool_outputs": tool_outputs
            }
        except Exception as e:
            print(f"⚠️ DoctorAgent model error: {e}")
            return {
                "triage": "Không khả dụng",
                "summary": "Lỗi khi gọi mô hình. Vui lòng thử lại sau.",
                "immediate_actions": [],
                "recommendations": [],
                "followup_questions": [],
                "tools_used": tools_used,
                "tool_outputs": tool_outputs,
                "disclaimer": "Thông tin tham khảo"
            }
