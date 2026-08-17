"""
Natyalaya - Vercel Serverless Function (Python)
Gurus: Vidhushi Keerthana Purshotham & Vidhushi Bhumika K
Handles /api/enroll, /api/enrollments, /api/schedule, /api/contact, and /api/health on Vercel.
"""

from http.server import BaseHTTPRequestHandler
import json
import os
import urllib.parse
import urllib.request
import urllib.error
import datetime
import uuid

# Memory fallback storage for serverless invocation
IN_MEMORY_ENROLLMENTS = [
    {
        "id": "natya-init-001",
        "created_at": "2026-08-16T15:00:00Z",
        "full_name": "Ananya Sundaram",
        "email": "ananya.sundaram@example.com",
        "phone": "+91 98450 12345",
        "level": "Beginner",
        "preferred_batch": "Weekend Morning (Sat-Sun 09:00 AM)",
        "message": "Excited to begin my classical dance journey from foundational Adavus!",
        "reference_id": "NATYA-2026-0811",
        "status": "Confirmed"
    },
    {
        "id": "natya-init-002",
        "created_at": "2026-08-16T15:10:00Z",
        "full_name": "Meera Raghavan",
        "email": "meera.raghavan@example.com",
        "phone": "+91 98840 56789",
        "level": "Intermediate",
        "preferred_batch": "Weekday Evening (Tue-Thu 05:30 PM)",
        "message": "Learned till Jatiswaram earlier, looking forward to Varnam & Abhinaya.",
        "reference_id": "NATYA-2026-0812",
        "status": "Confirmed"
    },
    {
        "id": "natya-init-003",
        "created_at": "2026-08-16T15:20:00Z",
        "full_name": "Priya Venkatesh",
        "email": "priya.venkat@example.com",
        "phone": "+91 94440 98765",
        "level": "Advanced",
        "preferred_batch": "Saturday Margam Intensive (04:00 PM)",
        "message": "Preparing for Arangetram recital under guru guidance.",
        "reference_id": "NATYA-2026-0813",
        "status": "Confirmed"
    }
]

class SupabaseClient:
    def __init__(self, url, key):
        self.url = url.rstrip("/") if url else ""
        self.key = key if key else ""

    def is_configured(self):
        return bool(self.url and self.key and "supabase.co" in self.url)

    def _headers(self):
        return {
            "apikey": self.key,
            "Authorization": f"Bearer {self.key}",
            "Content-Type": "application/json",
            "Prefer": "return=representation"
        }

    def insert_enrollment(self, data):
        if not self.is_configured():
            return None, "Supabase credentials not configured."
        endpoint = f"{self.url}/rest/v1/enrollments"
        payload = json.dumps(data).encode("utf-8")
        req = urllib.request.Request(endpoint, data=payload, headers=self._headers(), method="POST")
        try:
            with urllib.request.urlopen(req, timeout=8) as response:
                result = json.loads(response.read().decode("utf-8"))
                return result, None
        except Exception as e:
            return None, str(e)

    def get_enrollments(self):
        if not self.is_configured():
            return None, "Supabase credentials not configured."
        endpoint = f"{self.url}/rest/v1/enrollments?select=*&order=created_at.desc"
        req = urllib.request.Request(endpoint, headers=self._headers(), method="GET")
        try:
            with urllib.request.urlopen(req, timeout=8) as response:
                result = json.loads(response.read().decode("utf-8"))
                return result, None
        except Exception as e:
            return None, str(e)

    def delete_enrollment(self, record_id):
        if not self.is_configured():
            return None, "Supabase credentials not configured."
        endpoint = f"{self.url}/rest/v1/enrollments?or=(id.eq.{record_id},reference_id.eq.{record_id})"
        req = urllib.request.Request(endpoint, headers=self._headers(), method="DELETE")
        try:
            with urllib.request.urlopen(req, timeout=8) as response:
                return True, None
        except Exception as e:
            return False, str(e)

class handler(BaseHTTPRequestHandler):
    def _send_json(self, status_code, data):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization, apikey")
        self.end_headers()
        self.wfile.write(json.dumps(data, indent=2).encode("utf-8"))

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization, apikey")
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        supabase_url = os.environ.get("SUPABASE_URL", "")
        supabase_key = os.environ.get("SUPABASE_KEY", "")
        client = SupabaseClient(supabase_url, supabase_key)

        if path.endswith("/health"):
            self._send_json(200, {
                "status": "online",
                "platform": "Vercel Serverless Function",
                "supabase_configured": client.is_configured()
            })
            return

        if path.endswith("/config"):
            self._send_json(200, {
                "supabase_configured": client.is_configured(),
                "supabase_url": supabase_url[:25] + "..." if supabase_url else ""
            })
            return

        if path.endswith("/enrollments"):
            if client.is_configured():
                records, err = client.get_enrollments()
                if not err and records is not None:
                    self._send_json(200, {
                        "source": "supabase",
                        "count": len(records),
                        "enrollments": records
                    })
                    return
            self._send_json(200, {
                "source": "demo_registry",
                "count": len(IN_MEMORY_ENROLLMENTS),
                "enrollments": IN_MEMORY_ENROLLMENTS
            })
            return

        if path.endswith("/schedule"):
            self._send_json(200, {
                "batches": [
                    {
                        "id": "batch-1",
                        "level": "Beginner",
                        "title": "Aramandi & Adavu Foundations",
                        "days": "Saturday & Sunday",
                        "time": "09:00 AM - 10:30 AM",
                        "focus": "Tattadavu, Nattadavu, Samyutta Hastas, Talam Basics",
                        "guru": "Vidhushi Keerthana Purshotham",
                        "studio": "Hall 1 (Nataraja Mandapam)",
                        "status": "Open for Enrollment"
                    },
                    {
                        "id": "batch-2",
                        "level": "Beginner",
                        "title": "Evening Foundations & Rhythm",
                        "days": "Tuesday & Thursday",
                        "time": "05:00 PM - 06:30 PM",
                        "focus": "Kuditta Mettu, Kuditta Nattadavu, Asamyutta Hastas",
                        "guru": "Vidhushi Bhumika K",
                        "studio": "Hall 2 (Saraswati Hall)",
                        "status": "Open for Enrollment"
                    },
                    {
                        "id": "batch-3",
                        "level": "Intermediate",
                        "title": "Jatis & Abhinaya Expressions",
                        "days": "Tuesday & Thursday",
                        "time": "06:30 PM - 08:00 PM",
                        "focus": "Alarippu, Jatiswaram, Shabdam, Navarasas Introduction",
                        "guru": "Vidhushi Keerthana Purshotham",
                        "studio": "Hall 1 (Nataraja Mandapam)",
                        "status": "Filling Fast"
                    },
                    {
                        "id": "batch-4",
                        "level": "Intermediate",
                        "title": "Weekend Intensive Repertoire",
                        "days": "Saturday & Sunday",
                        "time": "11:00 AM - 12:30 PM",
                        "focus": "Complex Korvais, Speed variations (Kaalam), Padams",
                        "guru": "Vidhushi Bhumika K",
                        "studio": "Hall 2 (Saraswati Hall)",
                        "status": "Open for Enrollment"
                    },
                    {
                        "id": "batch-5",
                        "level": "Advanced",
                        "title": "Margam Masterclass & Varnam Sadhana",
                        "days": "Wednesday & Friday",
                        "time": "06:30 PM - 08:30 PM",
                        "focus": "Full Varnam, Thillana, Javalis, Nattuvangam mastery",
                        "guru": "Vidhushi Keerthana Purshotham & Vidhushi Bhumika K",
                        "studio": "Hall 1 (Nataraja Mandapam)",
                        "status": "Audition Required"
                    },
                    {
                        "id": "batch-6",
                        "level": "Advanced",
                        "title": "Arangetram Recital Intensive",
                        "days": "Saturday",
                        "time": "04:00 PM - 07:00 PM",
                        "focus": "Complete Margam recital, orchestra rehearsals, stage stamina",
                        "guru": "Vidhushi Keerthana Purshotham & Vidhushi Bhumika K",
                        "studio": "Main Stage Hall",
                        "status": "Special Batch"
                    }
                ]
            })
            return

        self._send_json(404, {"error": "API route not found"})

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        content_length = int(self.headers.get("Content-Length", 0))
        body_str = self.rfile.read(content_length).decode("utf-8") if content_length > 0 else "{}"
        try:
            body = json.loads(body_str)
        except Exception:
            body = {}

        supabase_url = os.environ.get("SUPABASE_URL", "")
        supabase_key = os.environ.get("SUPABASE_KEY", "")
        client = SupabaseClient(supabase_url, supabase_key)

        if path.endswith("/enroll"):
            full_name = str(body.get("full_name") or body.get("name") or "").strip()
            email = str(body.get("email") or "").strip()
            phone = str(body.get("phone") or "").strip()
            level = str(body.get("level") or "Beginner").strip()
            preferred_batch = str(body.get("preferred_batch") or "Weekend Morning (Sat-Sun 09:00 AM)").strip()
            message = str(body.get("message") or "").strip()

            if not full_name or not email:
                self._send_json(400, {"error": "Full name and email are required."})
                return

            ref_id = f"NATYA-{datetime.datetime.now().strftime('%Y')}-{str(uuid.uuid4().int)[:4]}"
            enrollment_record = {
                "id": str(uuid.uuid4()),
                "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "full_name": full_name,
                "email": email,
                "phone": phone if phone else "Not Provided",
                "level": level,
                "preferred_batch": preferred_batch,
                "message": message,
                "reference_id": ref_id,
                "status": "Confirmed"
            }

            IN_MEMORY_ENROLLMENTS.insert(0, enrollment_record)

            supabase_synced = False
            if client.is_configured():
                res, err = client.insert_enrollment(enrollment_record)
                if not err:
                    supabase_synced = True

            self._send_json(201, {
                "success": True,
                "message": f"Welcome to Natyalaya! Enrollment confirmed for {full_name}.",
                "reference_id": ref_id,
                "enrollment": enrollment_record,
                "supabase_synced": supabase_synced
            })
            return

        self._send_json(404, {"error": "Endpoint not found"})

    def do_DELETE(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        query = urllib.parse.parse_qs(parsed.query)
        record_id = query.get("id", [""])[0]

        supabase_url = os.environ.get("SUPABASE_URL", "")
        supabase_key = os.environ.get("SUPABASE_KEY", "")
        client = SupabaseClient(supabase_url, supabase_key)

        if client.is_configured() and record_id:
            client.delete_enrollment(record_id)

        self._send_json(200, {"success": True, "message": "Record deleted"})
