
from pathlib import Path
import hashlib
import json
import logging
import time
import uuid
from datetime import datetime, timezone

try:
    from .ai_summarizer import summarize_document, MODEL_NAME
except ImportError:
    from ai_summarizer import summarize_document, MODEL_NAME


BASE_DIR = Path(__file__).resolve().parent
LOG_FILE = BASE_DIR / "agent.log"
MAX_DOCUMENT_SIZE = 5 * 1024 * 1024


class JsonFormatter(logging.Formatter):
    def format(self, record):
        entry = {
            "timestamp": datetime.fromtimestamp(
                record.created, timezone.utc
            ).isoformat(),
            "level": record.levelname,
            "event": record.getMessage(),
            "run_id": getattr(record, "run_id", None),
            "sequence": getattr(record, "sequence", None),
            "details": getattr(record, "details", {})
        }

        if record.exc_info:
            entry["error"] = self.formatException(record.exc_info)

        return json.dumps(entry, ensure_ascii=False)


logger = logging.getLogger("document_summary_agent")
logger.setLevel(logging.INFO)
logger.propagate = False

if not logger.handlers:
    try:
        handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
        handler.setFormatter(JsonFormatter())
        logger.addHandler(handler)

    except OSError as error:
        fallback_handler = logging.StreamHandler()
        fallback_handler.setFormatter(JsonFormatter())
        logger.addHandler(fallback_handler)

        logger.warning(
            "audit_log_file_unavailable",
            extra={
                "run_id": None,
                "sequence": None,
                "details": {
                    "error_type": type(error).__name__,
                    "error_message": str(error),
                    "fallback": "console"
                }
            }
        )


def sha256_hash(data):
    return hashlib.sha256(data).hexdigest()


class DocumentSummaryAgent:

    def run(self, file_path):
        run_id = str(uuid.uuid4())
        start_time = time.perf_counter()
        sequence = 0
        previous_hash = "0" * 64
        current_stage = "initialization"

        def audit(event, **details):
            nonlocal sequence, previous_hash
            sequence += 1

            chain_payload = {
                "run_id": run_id,
                "sequence": sequence,
                "event": event,
                "details": details,
                "previous_hash": previous_hash
            }

            canonical_data = json.dumps(
                chain_payload,
                sort_keys=True,
                ensure_ascii=False,
                separators=(",", ":")
            )

            current_hash = sha256_hash(
                canonical_data.encode("utf-8")
            )

            logger.info(
                event,
                extra={
                    "run_id": run_id,
                    "sequence": sequence,
                    "details": {
                        **details,
                        "previous_hash": previous_hash,
                        "event_hash": current_hash
                    }
                }
            )

            previous_hash = current_hash
                

        audit(
            "execution_started",
            model=MODEL_NAME,
            decision="start"
        )

        try:
            # Stage 1: Input validation
            current_stage = "input_validation"
            stage_start = time.perf_counter()

            audit("input_validation_started")

            path = Path(file_path).expanduser()

            if path.suffix.lower() != ".txt":
                raise ValueError(
                    "Unsupported file type. Only .txt files are allowed."
                )

            if not path.exists():
                raise FileNotFoundError(
                    "Input document does not exist."
                )

            if not path.is_file():
                raise ValueError("Input path must be a file.")

            file_size = path.stat().st_size

            if file_size == 0:
                raise ValueError("Input document is empty.")

            if file_size > MAX_DOCUMENT_SIZE:
                raise ValueError("Document exceeds the 5 MB limit.")

            audit(
                "input_validation_completed",
                decision="ACCEPT",
                filename=path.name,
                size_bytes=file_size,
                duration_seconds=round(
                    time.perf_counter() - stage_start, 3
                )
            )

            # Stage 2: Document loading
            current_stage = "document_loading"
            stage_start = time.perf_counter()

            audit("document_loading_started")

            raw_document = path.read_bytes()
            document = raw_document.decode("utf-8")

            if not document.strip():
                raise ValueError(
                    "Document contains no readable text."
                )

            input_hash = sha256_hash(raw_document)

            audit(
                "document_loading_completed",
                decision="LOADED",
                input_sha256=input_hash,
                input_characters=len(document),
                duration_seconds=round(
                    time.perf_counter() - stage_start, 3
                )
            )

            # Stage 3: AI summarization
            current_stage = "summarization"
            stage_start = time.perf_counter()

            audit(
                "summarization_started",
                model=MODEL_NAME,
                decision="SUMMARIZE"
            )

            summary = summarize_document(document)

            summarization_duration = round(
                time.perf_counter() - stage_start, 3
            )

            if not isinstance(summary, str) or not summary.strip():
                raise ValueError(
                    "Summarizer returned an empty result."
                )

            summary_hash = sha256_hash(
                summary.encode("utf-8")
            )

            audit(
                "summarization_completed",
                decision="SUCCESS",
                model=MODEL_NAME,
                output_characters=len(summary),
                output_sha256=summary_hash,
                duration_seconds=summarization_duration
            )

            # Stage 4: Execution completion
            current_stage = "execution_completion"

            total_duration = round(
                time.perf_counter() - start_time, 3
            )

            audit(
                "execution_completed",
                status="SUCCESS",
                decision="ACCEPT_OUTPUT",
                total_duration_seconds=total_duration
            )

            result = {
                "run_id": run_id,
                "status": "SUCCESS",
                "summary": summary,
                "input_sha256": input_hash,
                "output_sha256": summary_hash,
                "model": MODEL_NAME,
                "duration_seconds": total_duration
            }

            print("\nAgent's Document Summary:\n")
            print(summary)
            print("\nRun ID:", run_id)
            print("Status: SUCCESS")
            print("Execution time:", total_duration, "seconds")

            return result

        except Exception as error:
            total_duration = round(
                time.perf_counter() - start_time, 3
            )

            audit(
                "execution_failed",
                status="FAILED",
                decision="REJECT",
                failed_stage=current_stage,
                error_type=type(error).__name__,
                error_message=str(error),
                total_duration_seconds=total_duration
            )

            print("\nAgent Error:", error)
            print("Run ID:", run_id)
            print("Status: FAILED")

            return {
                "run_id": run_id,
                "status": "FAILED",
                "error": str(error),
                "failed_stage": current_stage,
                "duration_seconds": total_duration
            }


if __name__ == "__main__":
    agent = DocumentSummaryAgent()
    document_path = input("Enter document path: ").strip()
    agent.run(document_path)
