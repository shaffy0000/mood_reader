import os
import random
from typing import Any, Dict, Optional
from flask import Flask, jsonify, request
from flask_cors import CORS
from dotenv import load_dotenv
from supabase import create_client, Client

load_dotenv()

app = Flask(__name__)
CORS(app)

# Supabase setup
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY") or os.getenv("SUPABASE_ANON_KEY")
supabase: Optional[Client] = None
if SUPABASE_URL and SUPABASE_KEY:
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)


def lookup_from_supabase(mood_slug: str) -> Optional[Dict[str, Any]]:
    """Fetch mood quote from Supabase table 'mood_quotes'."""
    if not supabase:
        print("Supabase client not initialized")
        return None
    try:
        # Case-insensitive partial match
        result = (
            supabase.table("mood_quotes")
            .select("type, arabic, urdu_translation, english_translation, reference, explanation_urdu, explanation_english")
            .ilike("mood", f"%{mood_slug}%")
            .execute()
        )
        print("Supabase fetch result:", result.data)
        if result.data and len(result.data) > 0:
            row = random.choice(result.data)
            return {
                "type": row.get("type", ""),
                "arabic": row.get("arabic", ""),
                "urdu_translation": row.get("urdu_translation", ""),
                "english_translation": row.get("english_translation", ""),
                "reference": row.get("reference", ""),
                "explanation_urdu": row.get("explanation_urdu", ""),
                "explanation_english": row.get("explanation_english", ""),
            }
        else:
            print(f"No rows found for mood: {mood_slug}")
    except Exception as e:
        import traceback
        print("Supabase error:", e)
        traceback.print_exc()
    return None


@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({"status": "ok"})


@app.route('/api/get_verse', methods=['POST'])
def get_verse():
    try:
        payload = request.get_json(silent=True) or {}
        mood = (payload.get('mood') or '').strip()
        if not mood:
            return jsonify({"error": "Missing 'mood' in JSON body"}), 400

        mood_slug = mood.lower()

        supa = lookup_from_supabase(mood_slug)
        if supa:
            return jsonify(supa)

        return jsonify({"error": f"No data found for mood '{mood}'"}), 404

    except Exception as e:
        print(f"/api/get_verse error: {e}")
        return jsonify({"error": "Internal server error"}), 500


if __name__ == '__main__':
    port = int(os.getenv('PORT', '5001'))
    app.run(host='0.0.0.0', port=port, debug=True)
