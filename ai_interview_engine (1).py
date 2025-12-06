# AI Interview Engine - Project Structure

```
ai-interview-engine/
│
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app & routes
│   ├── config.py               # Configuration & settings
│   ├── models.py               # Pydantic models (DTOs)
│   ├── prompts.py              # LLM prompts
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── llm_service.py      # LLM integration
│   │   ├── stt_service.py      # Speech-to-text
│   │   ├── evaluation_service.py
│   │   ├── summary_service.py
│   │   └── adaptive_service.py
│   │
│   └── utils/
│       ├── __init__.py
│       ├── json_parser.py      # JSON extraction utilities
│       └── pdf_generator.py    # PDF report generation
│
├── tmp_audio/                  # Temp audio files
├── reports/                    # Generated PDF reports
├── requirements.txt
├── .env                        # Environment variables
├── .env.example
└── README.md
```

---

## File: `requirements.txt`

```txt
fastapi==0.104.1
uvicorn[standard]==0.24.0
openai==1.3.0
pydantic==2.5.0
python-multipart==0.0.6
reportlab==4.0.7
python-dotenv==1.0.0
```

---

## File: `.env.example`

```bash
OPENAI_API_KEY=sk-your-key-here
LLM_MODEL=gpt-4o-mini
STT_MODEL=whisper-1
LLM_TEMPERATURE=0.3
REPORTS_DIR=reports
TEMP_AUDIO_DIR=tmp_audio
```

---

## File: `app/__init__.py`

```python
"""AI Interview Engine Package"""
__version__ = "1.0.0"
```

---

## File: `app/config.py`

```python
import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # API Keys
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    
    # Model Configuration
    LLM_MODEL: str = os.getenv("LLM_MODEL", "gpt-4o-mini")
    STT_MODEL: str = os.getenv("STT_MODEL", "whisper-1")
    LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.3"))
    
    # Directory Configuration
    REPORTS_DIR: str = os.getenv("REPORTS_DIR", "reports")
    TEMP_AUDIO_DIR: str = os.getenv("TEMP_AUDIO_DIR", "tmp_audio")
    
    # File Upload Settings
    ALLOWED_AUDIO_EXTENSIONS = {".mp3", ".mp4", ".mpeg", ".mpga", ".m4a", ".wav", ".webm"}
    MAX_AUDIO_FILE_SIZE = 25 * 1024 * 1024  # 25MB
    
    def __init__(self):
        # Create necessary directories
        os.makedirs(self.REPORTS_DIR, exist_ok=True)
        os.makedirs(self.TEMP_AUDIO_DIR, exist_ok=True)

settings = Settings()
```

---

## File: `app/models.py`

```python
from pydantic import BaseModel, Field
from typing import List, Optional

class AnswerEvaluationRequest(BaseModel):
    candidate_id: int
    interview_session_id: int
    question_id: int
    job_role: str
    question_text: str
    ideal_answer: str
    key_points: List[str]
    candidate_answer: str

class AnswerScore(BaseModel):
    accuracy_score: float = Field(..., ge=0, le=100)
    relevance_score: float = Field(..., ge=0, le=100)
    communication_score: float = Field(..., ge=0, le=100)
    sentiment: str
    confidence: str
    overall_score: float = Field(..., ge=0, le=100)
    strengths: List[str]
    weaknesses: List[str]
    improvement_tips: List[str]

class SummaryRequest(BaseModel):
    candidate_name: str
    job_role: str
    interview_session_id: int
    evaluations: List[dict]

class SummaryResponse(BaseModel):
    overall_rating_10: float = Field(..., ge=0, le=10)
    summary_paragraphs: List[str]
    strengths: List[str]
    improvement_areas: List[str]
    learning_path: List[str]
    recommendation: str
    pdf_path: Optional[str] = None

class AdaptiveRequest(BaseModel):
    job_role: str
    recent_history: List[dict]

class AdaptiveResponse(BaseModel):
    next_difficulty: str
    reason: str

class STTResponse(BaseModel):
    text: str

class ErrorResponse(BaseModel):
    error: bool = True
    message: str
    status_code: int
```

---

## File: `app/prompts.py`

```python
EVAL_PROMPT = """You are an expert technical interviewer evaluating a candidate's answer.

**Question Asked:** {question}

**Ideal Answer:** {ideal_answer}

**Key Points Expected:** {key_points}

**Candidate's Answer:** {candidate_answer}

Evaluate this answer across multiple dimensions and provide a detailed analysis in JSON format.

Return ONLY valid JSON with this exact structure:
{{
  "accuracy_score": <float 0-100>,
  "relevance_score": <float 0-100>,
  "communication_score": <float 0-100>,
  "sentiment": "<POSITIVE|NEUTRAL|NEGATIVE>",
  "confidence": "<HIGH|MEDIUM|LOW|UNCERTAIN>",
  "overall_score": <float 0-100>,
  "strengths": ["strength1", "strength2", ...],
  "weaknesses": ["weakness1", "weakness2", ...],
  "improvement_tips": ["tip1", "tip2", ...]
}}

Scoring Guidelines:
- **accuracy_score**: How correct and complete is the answer? (0-100)
- **relevance_score**: How well does it address the question? (0-100)
- **communication_score**: Clarity, structure, and articulation (0-100)
- **sentiment**: Overall tone (POSITIVE/NEUTRAL/NEGATIVE)
- **confidence**: How confident does the candidate sound? (HIGH/MEDIUM/LOW/UNCERTAIN)
- **overall_score**: Weighted average of the three scores
- **strengths**: 2-4 specific positive aspects
- **weaknesses**: 2-4 areas that need improvement
- **improvement_tips**: 2-4 actionable suggestions

Be constructive, fair, and specific in your evaluation."""

SUMMARY_PROMPT = """You are an expert interviewer creating a comprehensive interview evaluation report.

**Candidate Name:** {candidate_name}
**Job Role:** {job_role}

**All Question Evaluations:**
{evaluations_json}

Based on all the evaluations above, create a comprehensive summary report in JSON format.

Return ONLY valid JSON with this exact structure:
{{
  "overall_rating_10": <float 0-10>,
  "summary_paragraphs": ["paragraph1", "paragraph2", "paragraph3"],
  "strengths": ["strength1", "strength2", ...],
  "improvement_areas": ["area1", "area2", ...],
  "learning_path": ["step1", "step2", ...],
  "recommendation": "<STRONG_HIRE|HIRE|MAYBE|NO_HIRE with brief justification>"
}}

Guidelines:
- **overall_rating_10**: Overall performance score out of 10 (consider all dimensions)
- **summary_paragraphs**: 3-4 paragraphs summarizing the interview performance
- **strengths**: 3-5 key strengths demonstrated across all questions
- **improvement_areas**: 3-5 specific areas needing improvement
- **learning_path**: 5-7 specific, actionable learning resources or topics to study
- **recommendation**: Final hiring recommendation with 1-2 sentence justification

Be thorough, balanced, and provide actionable insights."""

ADAPTIVE_PROMPT = """You are an adaptive interview system that adjusts question difficulty based on candidate performance.

**Job Role:** {job_role}

**Recent Performance History:**
{history_json}

Based on the candidate's recent performance, determine the optimal difficulty level for the next question.

Return ONLY valid JSON with this exact structure:
{{
  "next_difficulty": "<EASY|MEDIUM|HARD|EXPERT>",
  "reason": "Brief explanation for this difficulty choice"
}}

Decision Logic:
- If candidate is struggling (scores < 60): Move to EASY or maintain current level
- If candidate is doing okay (scores 60-75): Stay at MEDIUM
- If candidate is excelling (scores 75-90): Move to HARD
- If candidate is exceptional (scores > 90): Move to EXPERT

Consider:
1. Recent score trends (improving vs declining)
2. Consistency across questions
3. Current difficulty level
4. Number of questions already asked

Provide a clear, specific reason for your decision."""
```

---

## File: `app/services/llm_service.py`

```python
from openai import OpenAI
from fastapi import HTTPException
from app.config import settings

client = OpenAI(api_key=settings.OPENAI_API_KEY)

class LLMService:
    @staticmethod
    def call_llm(prompt: str, max_tokens: int = 2000) -> str:
        """
        Call OpenAI's LLM with the given prompt.
        Returns the raw text response.
        """
        try:
            response = client.chat.completions.create(
                model=settings.LLM_MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert technical interviewer and evaluator. Always respond with valid JSON only, no additional text."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=settings.LLM_TEMPERATURE,
                max_tokens=max_tokens
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"LLM API error: {str(e)}")
```

---

## File: `app/services/stt_service.py`

```python
from openai import OpenAI
from fastapi import HTTPException
from app.config import settings

client = OpenAI(api_key=settings.OPENAI_API_KEY)

class STTService:
    @staticmethod
    def transcribe_audio(file_path: str) -> str:
        """
        Transcribe audio file using OpenAI Whisper.
        """
        try:
            with open(file_path, "rb") as audio_file:
                transcript = client.audio.transcriptions.create(
                    model=settings.STT_MODEL,
                    file=audio_file,
                    response_format="text"
                )
            return transcript
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"STT API error: {str(e)}")
```

---

## File: `app/services/evaluation_service.py`

```python
from fastapi import HTTPException
from app.models import AnswerEvaluationRequest, AnswerScore
from app.prompts import EVAL_PROMPT
from app.services.llm_service import LLMService
from app.utils.json_parser import extract_json_from_response

class EvaluationService:
    @staticmethod
    def evaluate_answer(req: AnswerEvaluationRequest) -> AnswerScore:
        """
        Evaluate a candidate's answer to an interview question.
        """
        prompt = EVAL_PROMPT.format(
            question=req.question_text,
            ideal_answer=req.ideal_answer,
            key_points=", ".join(req.key_points),
            candidate_answer=req.candidate_answer
        )
        
        raw_response = LLMService.call_llm(prompt)
        
        try:
            data = extract_json_from_response(raw_response)
        except ValueError as e:
            raise HTTPException(status_code=500, detail=f"Failed to parse LLM response: {str(e)}")
        
        try:
            return AnswerScore(
                accuracy_score=float(data.get("accuracy_score", 0.0)),
                relevance_score=float(data.get("relevance_score", 0.0)),
                communication_score=float(data.get("communication_score", 0.0)),
                sentiment=data.get("sentiment", "NEUTRAL"),
                confidence=data.get("confidence", "UNCERTAIN"),
                overall_score=float(data.get("overall_score", 0.0)),
                strengths=data.get("strengths", []),
                weaknesses=data.get("weaknesses", []),
                improvement_tips=data.get("improvement_tips", [])
            )
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Invalid response format: {str(e)}")
```

---

## File: `app/services/summary_service.py`

```python
import json
from fastapi import HTTPException
from app.models import SummaryRequest, SummaryResponse
from app.prompts import SUMMARY_PROMPT
from app.services.llm_service import LLMService
from app.utils.json_parser import extract_json_from_response
from app.utils.pdf_generator import generate_pdf_report

class SummaryService:
    @staticmethod
    def generate_summary(req: SummaryRequest) -> SummaryResponse:
        """
        Generate comprehensive interview summary with PDF report.
        """
        evaluations_json = json.dumps(req.evaluations, indent=2)
        
        prompt = SUMMARY_PROMPT.format(
            candidate_name=req.candidate_name,
            job_role=req.job_role,
            evaluations_json=evaluations_json
        )
        
        raw_response = LLMService.call_llm(prompt, max_tokens=3000)
        
        try:
            data = extract_json_from_response(raw_response)
        except ValueError as e:
            raise HTTPException(status_code=500, detail=f"Failed to parse LLM response: {str(e)}")
        
        try:
            summary = SummaryResponse(
                overall_rating_10=float(data.get("overall_rating_10", 0.0)),
                summary_paragraphs=data.get("summary_paragraphs", []),
                strengths=data.get("strengths", []),
                improvement_areas=data.get("improvement_areas", []),
                learning_path=data.get("learning_path", []),
                recommendation=data.get("recommendation", "")
            )
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Invalid response format: {str(e)}")
        
        # Generate PDF
        try:
            pdf_path = generate_pdf_report(
                summary,
                req.candidate_name,
                req.job_role,
                req.interview_session_id
            )
            summary.pdf_path = pdf_path
        except Exception as e:
            print(f"PDF generation failed: {str(e)}")
            summary.pdf_path = None
        
        return summary
```

---

## File: `app/services/adaptive_service.py`

```python
import json
from fastapi import HTTPException
from app.models import AdaptiveRequest, AdaptiveResponse
from app.prompts import ADAPTIVE_PROMPT
from app.services.llm_service import LLMService
from app.utils.json_parser import extract_json_from_response

class AdaptiveService:
    VALID_DIFFICULTIES = {"EASY", "MEDIUM", "HARD", "EXPERT"}
    
    @staticmethod
    def get_next_difficulty(req: AdaptiveRequest) -> AdaptiveResponse:
        """
        Determine optimal difficulty level for next question.
        """
        history_json = json.dumps(req.recent_history, indent=2)
        
        prompt = ADAPTIVE_PROMPT.format(
            job_role=req.job_role,
            history_json=history_json
        )
        
        raw_response = LLMService.call_llm(prompt, max_tokens=500)
        
        try:
            data = extract_json_from_response(raw_response)
        except ValueError as e:
            raise HTTPException(status_code=500, detail=f"Failed to parse LLM response: {str(e)}")
        
        difficulty = data.get("next_difficulty", "MEDIUM").upper()
        
        if difficulty not in AdaptiveService.VALID_DIFFICULTIES:
            difficulty = "MEDIUM"
        
        return AdaptiveResponse(
            next_difficulty=difficulty,
            reason=data.get("reason", "Based on performance analysis")
        )
```

---

## File: `app/utils/json_parser.py`

```python
import json

def extract_json_from_response(raw_text: str) -> dict:
    """
    Robustly extract and parse JSON from LLM response.
    Handles markdown code blocks and extra text.
    """
    text = raw_text.strip()
    
    # Remove markdown code blocks if present
    if text.startswith("```"):
        lines = text.split("\n")
        text = "\n".join(lines[1:-1]) if len(lines) > 2 else text
    
    # Try direct parsing first
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    
    # Try to find JSON object
    start = text.find("{")
    end = text.rfind("}")
    
    if start != -1 and end != -1 and end > start:
        try:
            return json.loads(text[start:end+1])
        except json.JSONDecodeError:
            pass
    
    raise ValueError("Could not extract valid JSON from LLM response")
```

---

## File: `app/utils/pdf_generator.py`

```python
import os
import uuid
from datetime import datetime
from typing import List
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from app.config import settings
from app.models import SummaryResponse

def generate_pdf_report(
    summary: SummaryResponse,
    candidate_name: str,
    job_role: str,
    session_id: int
) -> str:
    """
    Generate a professional PDF report with the interview summary.
    """
    file_name = f"interview_report_{session_id}_{uuid.uuid4().hex[:8]}.pdf"
    file_path = os.path.join(settings.REPORTS_DIR, file_name)

    c = canvas.Canvas(file_path, pagesize=A4)
    width, height = A4
    y = height - 50

    # Title
    c.setFont("Helvetica-Bold", 20)
    c.drawString(50, y, "AI Interview Evaluation Report")
    y -= 50

    # Candidate Info
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "Candidate Information")
    y -= 20
    c.setFont("Helvetica", 11)
    c.drawString(70, y, f"Name: {candidate_name}")
    y -= 18
    c.drawString(70, y, f"Position: {job_role}")
    y -= 18
    c.drawString(70, y, f"Session ID: {session_id}")
    y -= 18
    c.drawString(70, y, f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    y -= 30

    # Overall Rating
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, y, f"Overall Rating: {summary.overall_rating_10:.1f} / 10")
    y -= 35

    def draw_multiline_text(text: str, x: int, y_start: int, max_width: int) -> int:
        words = text.split()
        line = ""
        current_y = y_start
        
        for word in words:
            test_line = line + word + " "
            if c.stringWidth(test_line, "Helvetica", 11) < max_width:
                line = test_line
            else:
                if current_y < 80:
                    c.showPage()
                    current_y = height - 50
                c.drawString(x, current_y, line.strip())
                current_y -= 16
                line = word + " "
        
        if line:
            if current_y < 80:
                c.showPage()
                current_y = height - 50
            c.drawString(x, current_y, line.strip())
            current_y -= 16
        
        return current_y

    def draw_section(title: str, items: List[str], bullet: bool = True):
        nonlocal y
        if not items:
            return
        
        if y < 100:
            c.showPage()
            y = height - 50
        
        c.setFont("Helvetica-Bold", 13)
        c.drawString(50, y, title)
        y -= 22
        
        c.setFont("Helvetica", 11)
        for item in items:
            if y < 80:
                c.showPage()
                y = height - 50
            
            prefix = "• " if bullet else ""
            y = draw_multiline_text(f"{prefix}{item}", 70, y, width - 120)
            y -= 8
        
        y -= 15

    draw_section("Executive Summary", summary.summary_paragraphs, bullet=False)
    draw_section("Key Strengths", summary.strengths)
    draw_section("Areas for Improvement", summary.improvement_areas)
    draw_section("Recommended Learning Path", summary.learning_path)
    
    # Final Recommendation
    if y < 100:
        c.showPage()
        y = height - 50
    
    c.setFont("Helvetica-Bold", 13)
    c.drawString(50, y, "Final Recommendation")
    y -= 22
    c.setFont("Helvetica", 11)
    y = draw_multiline_text(summary.recommendation, 70, y, width - 120)

    c.showPage()
    c.save()
    return file_path
```

---

## File: `app/main.py`

```python
import os
import uuid
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.models import (
    AnswerEvaluationRequest, AnswerScore,
    SummaryRequest, SummaryResponse,
    AdaptiveRequest, AdaptiveResponse,
    STTResponse, ErrorResponse
)
from app.services.evaluation_service import EvaluationService
from app.services.summary_service import SummaryService
from app.services.adaptive_service import AdaptiveService
from app.services.stt_service import STTService

app = FastAPI(
    title="AI Interview Engine",
    version="1.0.0",
    description="AI-powered interview evaluation system"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for your Spring Boot app
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    """Health check endpoint."""
    return {
        "status": "online",
        "service": "AI Interview Engine",
        "version": "1.0.0",
        "endpoints": ["/stt", "/evaluate-answer", "/summary", "/adaptive-next"]
    }

@app.get("/health")
def health_check():
    """Detailed health check."""
    return {
        "status": "healthy",
        "openai_configured": bool(settings.OPENAI_API_KEY),
        "directories": {
            "reports": os.path.exists(settings.REPORTS_DIR),
            "temp_audio": os.path.exists(settings.TEMP_AUDIO_DIR)
        }
    }

@app.post("/stt", response_model=STTResponse)
async def speech_to_text(file: UploadFile = File(...)):
    """
    Speech-to-Text endpoint.
    Accepts audio file and returns transcribed text.
    """
    file_ext = os.path.splitext(file.filename)[1].lower()
    
    if file_ext not in settings.ALLOWED_AUDIO_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file format. Allowed: {', '.join(settings.ALLOWED_AUDIO_EXTENSIONS)}"
        )
    
    temp_name = f"temp_{uuid.uuid4().hex}{file_ext}"
    temp_path = os.path.join(settings.TEMP_AUDIO_DIR, temp_name)
    
    try:
        content = await file.read()
        with open(temp_path, "wb") as f:
            f.write(content)
        
        text = STTService.transcribe_audio(temp_path)
        
        return STTResponse(text=text)
    
    finally:
        if os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except:
                pass

@app.post("/evaluate-answer", response_model=AnswerScore)
def evaluate_answer(req: AnswerEvaluationRequest):
    """Evaluate a candidate's answer."""
    return EvaluationService.evaluate_answer(req)

@app.post("/summary", response_model=SummaryResponse)
def generate_summary(req: SummaryRequest):
    """Generate comprehensive interview summary with PDF."""
    return SummaryService.generate_summary(req)

@app.post("/adaptive-next", response_model=AdaptiveResponse)
def adaptive_next_question(req: AdaptiveRequest):
    """Determine optimal difficulty for next question."""
    return AdaptiveService.get_next_difficulty(req)

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return ErrorResponse(
        message=exc.detail,
        status_code=exc.status_code
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

---

## File: `README.md`

```markdown
# AI Interview Engine

AI-powered interview evaluation system with speech-to-text, answer evaluation, and adaptive difficulty.

## Features

- 🎤 Speech-to-Text transcription
- 📊 Detailed answer evaluation with scores
- 📄 PDF report generation
- 🎯 Adaptive difficulty adjustment
- 🤖 OpenAI GPT-4 & Whisper integration

## Setup

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Configure environment:**
```bash
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

3. **Run the server:**
```bash
python -m app.main
# Or use uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## API Endpoints

- `GET /` - Health check
- `POST /stt` - Transcribe audio to text
- `POST /evaluate-answer` - Evaluate single answer
- `POST /summary` - Generate interview summary + PDF
- `POST /adaptive-next` - Get next question difficulty

## Project Structure

See the file tree above for complete structure.

## Testing

```bash
curl http://localhost:8000/health
```

## Integration with Spring Boot

Configure your Spring Boot `application.yml`:

```yaml
ai:
  service:
    base-url: http://localhost:8000
    endpoints:
      stt: /stt
      evaluate: /evaluate-answer
      summary: /summary
      adaptive: /adaptive-next
```
```
