from fastapi import APIRouter
from pydantic import BaseModel
from difflib import get_close_matches
from app.db.connection import get_connection
from datetime import datetime

router = APIRouter()

class CancelInput(BaseModel):
    raw_main: str
    raw_sub: str


def partial_match(raw: str, candidates: list[str], min_word_length: int = 4) -> str | None:
    raw_lower = raw.lower().strip()
    raw_words_all = raw_lower.split()

    # Meaningful words (4+ chars) for primary scoring
    raw_words_long = [w for w in raw_words_all if len(w) >= min_word_length]

    # Short words (2-3 chars) as tiebreaker
    raw_words_short = [w for w in raw_words_all if 2 <= len(w) < min_word_length]

    # Single characters as final tiebreaker (e.g. "c" for color, "s" for size)
    raw_words_single = [w for w in raw_words_all if len(w) == 1]

    if not raw_words_long and not raw_words_short and not raw_words_single:
        return None

    best = None
    best_score = 0

    for candidate in candidates:
        candidate_lower = candidate.lower()
        words_in_candidate = candidate_lower.split()

        # Primary score — meaningful words (weight 3)
        long_score = sum(3 for word in raw_words_long if word in candidate_lower)

        # Tiebreaker — short words as whole words only (weight 2)
        short_score = sum(
            2 for word in raw_words_short
            if word in words_in_candidate
        )

        # Final tiebreaker — single char must match START of any word in candidate (weight 1)
        single_score = sum(
            1 for char in raw_words_single
            if any(word.startswith(char) for word in words_in_candidate)
        )

        total_score = long_score + short_score + single_score
        print(f"  candidate: '{candidate}' | long={long_score} short={short_score} single={single_score} total={total_score}")

        if total_score > best_score:
            best_score = total_score
            best = candidate

    print(f"best match: {best} (score={best_score})")
    return best if best_score > 0 else None


def match_value(raw: str, candidates: list[str]) -> str | None:
    # Try difflib first
    matches = get_close_matches(raw, candidates, n=1, cutoff=0.5)
    if matches:
        return matches[0]
    # Fallback to partial keyword match
    return partial_match(raw, candidates)


@router.post("/api/cancel/correct")
def correct_cancel_reason(data: CancelInput):

    conn = get_connection()
    cursor = conn.cursor()

    # Step 1: Load all main reasons
    cursor.execute("SELECT id, main_reason FROM main_reasons")
    main_rows = cursor.fetchall()
    main_reasons_list = [row["main_reason"] for row in main_rows]

    # Step 2: Match main reason
    matched_main = match_value(data.raw_main, main_reasons_list)

    # If main didn't match — return exact raw input for both
    if not matched_main:
        cursor.execute(
            """
            INSERT INTO cancel_corrections (raw_main, raw_sub, matched_main, matched_sub, created_at)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (data.raw_main, data.raw_sub, data.raw_main, data.raw_sub, datetime.now())
        )
        conn.commit()
        conn.close()
        return {
            "raw_main": data.raw_main,
            "raw_sub": data.raw_sub,
            "matched_main": data.raw_main,
            "matched_sub": data.raw_sub,
            "note": "No match found. Returning exact raw input."
        }

    # Step 3: Get id of matched main
    matched_main_id = next(
        row["id"] for row in main_rows if row["main_reason"] == matched_main
    )

    # Step 4: Load sub reasons for matched main only
    cursor.execute(
        "SELECT sub_reason FROM sub_reasons WHERE main_reason_id = %s",
        (matched_main_id,)
    )
    sub_rows = cursor.fetchall()
    sub_reasons_list = [row["sub_reason"] for row in sub_rows]

    # Step 5: Match sub reason
    matched_sub = match_value(data.raw_sub, sub_reasons_list)

    # If sub didn't match — return exact raw input for both
    if not matched_sub:
        cursor.execute(
            """
            INSERT INTO cancel_corrections (raw_main, raw_sub, matched_main, matched_sub, created_at)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (data.raw_main, data.raw_sub, data.raw_main, data.raw_sub, datetime.now())
        )
        conn.commit()
        conn.close()
        return {
            "raw_main": data.raw_main,
            "raw_sub": data.raw_sub,
            "matched_main": data.raw_main,
            "matched_sub": data.raw_sub,
            "note": "No match found. Returning exact raw input."
        }

    # Step 6: Both matched — save and return canonical values
    cursor.execute(
        """
        INSERT INTO cancel_corrections (raw_main, raw_sub, matched_main, matched_sub, created_at)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (data.raw_main, data.raw_sub, matched_main, matched_sub, datetime.now())
    )
    conn.commit()
    conn.close()

    return {
        "raw_main": data.raw_main,
        "raw_sub": data.raw_sub,
        "matched_main": matched_main,
        "matched_sub": matched_sub
    }