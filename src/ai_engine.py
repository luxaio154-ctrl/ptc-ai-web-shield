# src/ai_engine.py — เชื่อมต่อ Gemini API
import os
from dotenv import load_dotenv
import google.generativeai as genai
from cachetools import TTLCache
from prompt_builder import build_prompt

# ── โหลด API Key จาก .env ────────────────────
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# ── ตั้งค่า Model ─────────────────────────────
MODEL_NAME = "gemini-2.0-flash"
model = genai.GenerativeModel(
    MODEL_NAME,
    generation_config={
        "temperature": 0.3,
        "max_output_tokens": 1500,
    }
)

# ── Cache: ไม่เรียก AI ซ้ำถ้าสแกน URL เดิม ──
# maxsize=50 เก็บได้ 50 URL, ttl=3600 หมดอายุใน 1 ชั่วโมง
_cache = TTLCache(maxsize=50, ttl=3600)

def _basic_analysis(scan_result: dict, error_message: str) -> str:
    """
    วิเคราะห์พื้นฐานแทน AI กรณี Gemini API quota เต็มหรือเรียกไม่สำเร็จ
    """
    headers = scan_result.get("headers", {})
    ssl_data = scan_result.get("ssl", {})
    html_data = scan_result.get("html", {})

    missing_headers = headers.get("headers_missing", [])
    external_scripts = html_data.get("external_scripts", [])
    insecure_forms = html_data.get("insecure_forms", [])

    lines = [
        "⚠️ ตอนนี้เรียก Gemini API ไม่ได้ จึงแสดงผลวิเคราะห์พื้นฐานจากระบบแทน",
        "",
        f"- URL: {scan_result.get('url', '-')}",
        f"- คะแนน Security Headers: {headers.get('score', 0)}/100",
        f"- SSL: {'ปลอดภัย' if ssl_data.get('valid') else 'มีปัญหา'}",
        f"- Headers ที่ขาด: {len(missing_headers)} ตัว",
        f"- External scripts: {len(external_scripts)} รายการ",
        f"- Insecure forms: {len(insecure_forms)} รายการ",
        "",
        "ข้อแนะนำเร่งด่วน:",
    ]

    if missing_headers:
        lines.append(f"- เพิ่ม Security Headers ที่ยังขาด: {', '.join(missing_headers)}")
    if not ssl_data.get("valid"):
        lines.append("- ตรวจสอบ SSL Certificate และบังคับใช้งาน HTTPS")
    if insecure_forms:
        lines.append("- แก้ form ที่ส่งข้อมูลผ่าน HTTP ให้เป็น HTTPS ทั้งหมด")
    if external_scripts:
        lines.append("- ตรวจสอบ external scripts ว่ามาจากแหล่งที่เชื่อถือได้")
    if not missing_headers and ssl_data.get("valid") and not insecure_forms:
        lines.append("- โดยรวมไม่พบปัญหาร้ายแรงจากข้อมูลที่ scanner ตรวจได้")

    lines.extend([
        "",
        "หมายเหตุ:",
        "- ข้อความนี้ไม่ใช่ผลจาก Gemini เพราะ API quota เต็ม",
        f"- รายละเอียด error: {error_message.splitlines()[0]}",
    ])

    return "\n".join(lines)

def analyze(scan_result: dict) -> dict:
    """
    รับ scan_result จาก scanner.py
    ส่งคืน dict ที่มี analysis และ score สรุป
    """
    url = scan_result.get("url", "")

    # ตรวจ cache ก่อน — ถ้ามีผลแล้วไม่ต้องเรียก API ใหม่
    if url in _cache:
        return _cache[url]

    result = {
        "analysis": "",     # คำวิเคราะห์จาก AI
        "risk_level": "",   # HIGH / MEDIUM / LOW
        "score": 0,          # คะแนน headers 0-100
        "error": None
    }

    try:
        # 1. สร้าง prompt จากข้อมูล scan
        prompt = build_prompt(scan_result)

        # 2. ส่ง prompt ให้ Gemini
        response = model.generate_content(prompt)
        result["analysis"] = response.text

        # 3. คำนวณ risk level จากคะแนน
        score = scan_result.get("headers", {}).get("score", 0)
        result["score"] = score
        if   score >= 70: result["risk_level"] = "LOW"
        elif score >= 40: result["risk_level"] = "MEDIUM"
        else:            result["risk_level"] = "HIGH"

        # 4. บันทึก cache เพื่อไม่ต้องเรียก API ซ้ำ
        _cache[url] = result

    except Exception as e:
        result["error"] = str(e)
        score = scan_result.get("headers", {}).get("score", 0)
        result["score"] = score
        if   score >= 70: result["risk_level"] = "LOW"
        elif score >= 40: result["risk_level"] = "MEDIUM"
        else:            result["risk_level"] = "HIGH"

        error_text = str(e)
        if "429" in error_text or "quota" in error_text.lower():
            result["analysis"] = _basic_analysis(scan_result, error_text)
            _cache[url] = result
        else:
            result["analysis"] = f"❌ เรียก AI ไม่สำเร็จ: {e}"

    return result
