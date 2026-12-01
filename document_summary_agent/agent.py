
from pathlib import Path
import json
import logging
import time
import uuid
from datetime import datetime, timezone

try:
    from .ai_summarizer import summarize_document
except ImportError:
    from ai_summarizer import summarize_document


BASE_DIR = Path(__file__).resolve().parent
LOG_FILE = BASE_DIR / "agent.log"


class JsonFormatter(logging.Formatter):
    def format(self, record):
        entry = {
            "timestamp": datetime.fromtimestamp(
                record.created, timezone.utc
            ).isoformat(),
            "level": record.levelname,
            "event": record.getMessage()
        }

        if hasattr(record, "run_id"):
            entry["run_id"] = record.run_id

        if hasattr(record, "details"):
            entry["details"] = record.details

        if record.exc_info:
            entry["error"] = self.formatException(record.exc_info)

        return json.dumps(entry, ensure_ascii=False)


logger = logging.getLogger("document_summary_agent")
logger.setLevel(logging.INFO)
logger.propagate = False

if not logger.handlers:
    handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)


class DocumentSummaryAgent:

    def run(self, file_path):
        run_id = str(uuid.uuid4())
        start_time = time.perf_counter()

        def audit(event, **details):
            logger.info(
                event,
                extra={"run_id": run_id, "details": details}
            )

        audit("execution_started")

        try:
            path = Path(file_path).expanduser()

            if not path.exists():
                raise FileNotFoundError(
                    "Input document does not exist."
                )

            if not path.is_file():
                raise ValueError("Input path must be a file.")

            if path.stat().st_size == 0:
                raise ValueError("Input document is empty.")

            if path.stat().st_size > 5 * 1024 * 1024:
                raise ValueError("Document exceeds the 5 MB limit.")

            audit(
                "input_validated",
                filename=path.name,
                size_bytes=path.stat().st_size
            )

            document = path.read_text(encoding="utf-8")

            if not document.strip():
                raise ValueError(
                    "Document contains no readable text."
                )

            audit("document_loaded")

            print("\nAgent is reading the document...")

            audit("summarization_started")
            summarization_start = time.perf_counter()

            summary = summarize_document(document)

            summarization_duration = round(
                time.perf_counter() - summarization_start, 3
            )

            if not isinstance(summary, str) or not summary.strip():
                raise ValueError(
                    "Summarizer returned an empty result."
                )

            audit(
                "summarization_completed",
                output_characters=len(summary),
                duration_seconds=summarization_duration
            )

            duration = round(
                time.perf_counter() - start_time, 3
            )

            audit(
                "execution_completed",
                status="SUCCESS",
                duration_seconds=duration
            )

            result = {
                "run_id": run_id,
                "status": "SUCCESS",
                "summary": summary,
                "duration_seconds": duration
            }

            print("\nAgent's Document Summary:\n")
            print(summary)
            print("\nRun ID:", run_id)
            print("Status: SUCCESS")
            print("Execution time:", duration, "seconds")

            return result

        except Exception as error:
            duration = round(
                time.perf_counter() - start_time, 3
            )

            audit(
                "execution_failed",
                error_type=type(error).__name__,
                error_message=str(error),
                duration_seconds=duration
            )

            print("\nAgent Error:", error)
            print("Run ID:", run_id)
            print("Status: FAILED")

            return {
                "run_id": run_id,
                "status": "FAILED",
                "error": str(error),
                "duration_seconds": duration
            }


if __name__ == "__main__":
    agent = DocumentSummaryAgent()
    document_path = input("Enter document path: ").strip()
    agent.run(document_path)
