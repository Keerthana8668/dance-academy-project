"""
Natyalaya - Backend Server
Classical Indian Mysuru Shaili Bharatanatyam Dance Academy
Artistic Directors: Vidhushi Keerthana Purshotham & Vidhushi Bhumika K
Full-featured Python backend with Supabase REST integration, local persistence fallback, and static asset serving.
"""

import http.server
import socketserver
import json
import os
import sys
import urllib.request
import urllib.parse
import urllib.error
import datetime
import uuid
import mimetypes

PORT = int(os.environ.get("PORT", 8000))
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
ENROLLMENTS_FILE = os.path.join(DATA_DIR, "enrollments.json")
INQUIRIES_FILE = os.path.join(DATA_DIR, "inquiries.json")
CONFIG_FILE = os.path.join(DATA_DIR, "config.json")

# Ensure data directory exists
os.makedirs(DATA_DIR, exist_ok=True)

# Default initial seed data if local store is empty
DEFAULT_ENROLLMENTS = [
    {
        "id": "natya-init-001",
        "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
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
        "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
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
        "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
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

def load_config():
    """Load configuration from environment variables or config file."""
    config = {
        "supabase_url": os.environ.get("SUPABASE_URL", "").strip(),
        "supabase_key": os.environ.get("SUPABASE_KEY", "").strip()
    }
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                file_config = json.load(f)
                if not config["supabase_url"] and file_config.get("supabase_url"):
                    config["supabase_url"] = file_config["supabase_url"]
                if not config["supabase_key"] and file_config.get("supabase_key"):
                    config["supabase_key"] = file_config["supabase_key"]
        except Exception as e:
            print(f"[Warning] Could not read {CONFIG_FILE}: {e}")
    return config

def save_config(supabase_url, supabase_key):
    """Save Supabase configuration to config.json."""
    config = {
        "supabase_url": supabase_url.strip(),
        "supabase_key": supabase_key.strip()
    }
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2)
    return config

def load_local_enrollments():
    """Load enrollments from local JSON storage."""
    if not os.path.exists(ENROLLMENTS_FILE):
        save_local_enrollments(DEFAULT_ENROLLMENTS)
        return DEFAULT_ENROLLMENTS
    try:
        with open(ENROLLMENTS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return DEFAULT_ENROLLMENTS

def save_local_enrollments(enrollments):
    """Save enrollments to local JSON storage."""
    with open(ENROLLMENTS_FILE, "w", encoding="utf-8") as f:
        json.dump(enrollments, f, indent=2)

def load_local_inquiries():
    """Load contact inquiries from local JSON storage."""
    if not os.path.exists(INQUIRIES_FILE):
        return []
    try:
        with open(INQUIRIES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []

def save_local_inquiries(inquiries):
    """Save contact inquiries to local JSON storage."""
    with open(INQUIRIES_FILE, "w", encoding="utf-8") as f:
        json.dump(inquiries, f, indent=2)

# ==============================================================================
# Supabase REST API Client Helper
# ==============================================================================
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
        """Insert enrollment into Supabase table 'enrollments'."""
        if not self.is_configured():
            return None, "Supabase credentials not configured."
        endpoint = f"{self.url}/rest/v1/enrollments"
        payload = json.dumps(data).encode("utf-8")
        req = urllib.request.Request(endpoint, data=payload, headers=self._headers(), method="POST")
        try:
            with urllib.request.urlopen(req, timeout=8) as response:
                result = json.loads(response.read().decode("utf-8"))
                return result, None
        except urllib.error.HTTPError as e:
            err_msg = e.read().decode("utf-8")
            return None, f"Supabase HTTP Error {e.code}: {err_msg}"
        except Exception as e:
            return None, f"Supabase connection error: {str(e)}"

    def get_enrollments(self):
        """Fetch all enrollments from Supabase."""
        if not self.is_configured():
            return None, "Supabase credentials not configured."
        endpoint = f"{self.url}/rest/v1/enrollments?select=*&order=created_at.desc"
        req = urllib.request.Request(endpoint, headers=self._headers(), method="GET")
        try:
            with urllib.request.urlopen(req, timeout=8) as response:
                result = json.loads(response.read().decode("utf-8"))
                return result, None
        except urllib.error.HTTPError as e:
            err_msg = e.read().decode("utf-8")
            return None, f"Supabase HTTP Error {e.code}: {err_msg}"
        except Exception as e:
            return None, f"Supabase connection error: {str(e)}"

    def delete_enrollment(self, record_id):
        """Delete enrollment from Supabase by ID or reference_id."""
        if not self.is_configured():
            return None, "Supabase credentials not configured."
        # Attempt match by id or reference_id
        endpoint = f"{self.url}/rest/v1/enrollments?or=(id.eq.{record_id},reference_id.eq.{record_id})"
        req = urllib.request.Request(endpoint, headers=self._headers(), method="DELETE")
        try:
            with urllib.request.urlopen(req, timeout=8) as response:
                return True, None
        except Exception as e:
            return False, str(e)

    def insert_inquiry(self, data):
        """Insert inquiry into Supabase table 'contact_inquiries'."""
        if not self.is_configured():
            return None, "Supabase credentials not configured."
        endpoint = f"{self.url}/rest/v1/contact_inquiries"
        payload = json.dumps(data).encode("utf-8")
        req = urllib.request.Request(endpoint, data=payload, headers=self._headers(), method="POST")
        try:
            with urllib.request.urlopen(req, timeout=8) as response:
                result = json.loads(response.read().decode("utf-8"))
                return result, None
        except Exception as e:
            return None, str(e)

# ==============================================================================
# HTTP Request Handler
# ==============================================================================
class NatyalayaHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def end_headers(self):
        # Enable CORS for API routes
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization, apikey")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def _send_json(self, status_code, data):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(data, indent=2).encode("utf-8"))

    def _read_body_json(self):
        try:
            content_length = int(self.headers.get("Content-Length", 0))
            if content_length <= 0:
                return {}
            body = self.rfile.read(content_length).decode("utf-8")
            return json.loads(body)
        except Exception as e:
            print(f"[Error] Failed to parse JSON body: {e}")
            return None

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        # 1. API: Health Check
        if path == "/api/health":
            cfg = load_config()
            client = SupabaseClient(cfg["supabase_url"], cfg["supabase_key"])
            self._send_json(200, {
                "status": "online",
                "service": "Natyalaya Backend API (Vidhushi Keerthana Purshotham & Vidhushi Bhumika K)",
                "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "supabase_configured": client.is_configured(),
                "supabase_url": cfg["supabase_url"][:25] + "..." if cfg["supabase_url"] else ""
            })
            return

        # 2. API: Get Config status
        if path == "/api/config":
            cfg = load_config()
            self._send_json(200, {
                "supabase_configured": bool(cfg["supabase_url"] and cfg["supabase_key"]),
                "supabase_url": cfg["supabase_url"],
                "supabase_key_masked": (cfg["supabase_key"][:6] + "..." + cfg["supabase_key"][-4:]) if cfg["supabase_key"] else ""
            })
            return

        # 3. API: Get Enrollments
        if path == "/api/enrollments":
            cfg = load_config()
            client = SupabaseClient(cfg["supabase_url"], cfg["supabase_key"])
            
            # Try fetching from Supabase first
            if client.is_configured():
                records, err = client.get_enrollments()
                if not err and records is not None:
                    self._send_json(200, {
                        "source": "supabase",
                        "count": len(records),
                        "enrollments": records
                    })
                    return
                print(f"[Supabase Fallback] {err}. Serving local storage.")

            # Fallback to local storage
            local_data = load_local_enrollments()
            self._send_json(200, {
                "source": "local_storage",
                "count": len(local_data),
                "enrollments": local_data,
                "note": "Using local database. Connect Supabase to sync in real-time."
            })
            return

        # 4. API: Get Schedule Information
        if path == "/api/schedule":
            schedule_data = [
                {
                    "id": "batch-1",
                    "level": "Beginner",
                    "title": "Aramandi & Adavu Foundations",
                    "days": "Saturday & Sunday",
                    "time": "09:00 AM - 10:30 AM",
                    "focus": "Tattadavu, Nattadavu, Samyutta Hastas, Talam Basics",
                    "guru": "Vidhushi Keerthana Purshotham",
                    "studio": "Hall 1 (Nataraja Mandapam)",
                    "capacity": 15,
                    "available_seats": 4,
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
                    "capacity": 12,
                    "available_seats": 3,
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
                    "capacity": 10,
                    "available_seats": 2,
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
                    "capacity": 12,
                    "available_seats": 5,
                    "status": "Open for Enrollment"
                },
                {
                    "id": "batch-5",
                    "level": "Advanced",
                    "title": "Margam Masterclass & Varnam Sadhana",
                    "days": "Wednesday & Friday",
                    "time": "06:30 PM - 08:30 PM",
                    "focus": "Full Varnam, Thillana, Javalis, Nattuvangam rhythm mastery",
                    "guru": "Vidhushi Keerthana Purshotham & Vidhushi Bhumika K",
                    "studio": "Hall 1 (Nataraja Mandapam)",
                    "capacity": 8,
                    "available_seats": 2,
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
                    "capacity": 6,
                    "available_seats": 1,
                    "status": "Special Batch"
                }
            ]
            self._send_json(200, {"batches": schedule_data})
            return

        # Serve static files default to index.html
        if path == "/" or path == "":
            self.path = "/index.html"
        return super().do_GET()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        # 1. API: Update Supabase Configuration
        if path == "/api/config":
            body = self._read_body_json()
            if not body or not isinstance(body, dict):
                self._send_json(400, {"error": "Invalid request body"})
                return
            supabase_url = body.get("supabase_url", "")
            supabase_key = body.get("supabase_key", "")
            save_config(supabase_url, supabase_key)
            self._send_json(200, {
                "success": True,
                "message": "Supabase configuration updated successfully",
                "supabase_configured": bool(supabase_url and supabase_key)
            })
            return

        # 2. API: Enroll Student
        if path == "/api/enroll":
            body = self._read_body_json()
            if not body:
                self._send_json(400, {"error": "Invalid JSON payload"})
                return

            full_name = str(body.get("full_name") or body.get("name") or "").strip()
            email = str(body.get("email") or "").strip()
            phone = str(body.get("phone") or "").strip()
            level = str(body.get("level") or "Beginner").strip()
            preferred_batch = str(body.get("preferred_batch") or "Weekend Morning (Sat-Sun 09:00 AM)").strip()
            message = str(body.get("message") or "").strip()

            # Validation
            if not full_name:
                self._send_json(400, {"error": "Full name is required."})
                return
            if not email or "@" not in email or "." not in email:
                self._send_json(400, {"error": "A valid email address is required."})
                return
            if level not in ["Beginner", "Intermediate", "Advanced"]:
                level = "Beginner"

            # Create Record
            ref_num = f"NATYA-{datetime.datetime.now().strftime('%Y')}-{str(uuid.uuid4().int)[:4]}"
            enrollment_record = {
                "id": str(uuid.uuid4()),
                "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "full_name": full_name,
                "email": email,
                "phone": phone if phone else "Not Provided",
                "level": level,
                "preferred_batch": preferred_batch,
                "message": message,
                "reference_id": ref_num,
                "status": "Confirmed"
            }

            # Always save to local database as dependable backup
            local_list = load_local_enrollments()
            local_list.insert(0, enrollment_record)
            save_local_enrollments(local_list)

            # Try saving to Supabase if configured
            cfg = load_config()
            client = SupabaseClient(cfg["supabase_url"], cfg["supabase_key"])
            supabase_saved = False
            supabase_err = None

            if client.is_configured():
                supa_res, supabase_err = client.insert_enrollment(enrollment_record)
                if not supabase_err:
                    supabase_saved = True
                else:
                    print(f"[Supabase Insert Warning] {supabase_err}")

            self._send_json(201, {
                "success": True,
                "message": f"Welcome to Natyalaya! Enrollment confirmed for {full_name}.",
                "reference_id": ref_num,
                "enrollment": enrollment_record,
                "supabase_synced": supabase_saved,
                "storage_mode": "Supabase Cloud Database" if supabase_saved else "Local Academy Database (Supabase Ready)"
            })
            return

        # 3. API: Contact Message
        if path == "/api/contact":
            body = self._read_body_json()
            if not body:
                self._send_json(400, {"error": "Invalid JSON payload"})
                return

            name = str(body.get("name") or "").strip()
            email = str(body.get("email") or "").strip()
            phone = str(body.get("phone") or "").strip()
            subject = str(body.get("subject") or "General Inquiry").strip()
            message = str(body.get("message") or "").strip()

            if not name or not email or not message:
                self._send_json(400, {"error": "Name, email, and message are required."})
                return

            inquiry = {
                "id": str(uuid.uuid4()),
                "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "name": name,
                "email": email,
                "phone": phone,
                "subject": subject,
                "message": message
            }

            inquiries = load_local_inquiries()
            inquiries.insert(0, inquiry)
            save_local_inquiries(inquiries)

            # Try Supabase sync
            cfg = load_config()
            client = SupabaseClient(cfg["supabase_url"], cfg["supabase_key"])
            if client.is_configured():
                client.insert_inquiry(inquiry)

            self._send_json(200, {
                "success": True,
                "message": "Thank you for reaching out. Vidhushi Keerthana Purshotham and Vidhushi Bhumika K will respond shortly."
            })
            return

        self._send_json(404, {"error": "Endpoint not found"})

    def do_DELETE(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path.startswith("/api/enrollments"):
            query_params = urllib.parse.parse_qs(parsed.query)
            record_id = query_params.get("id", [""])[0]
            if not record_id and "/" in path.lstrip("/api/enrollments/"):
                record_id = path.split("/")[-1]

            if not record_id:
                self._send_json(400, {"error": "Record ID is required for deletion."})
                return

            # Delete from local storage
            local_list = load_local_enrollments()
            updated_list = [r for r in local_list if r.get("id") != record_id and r.get("reference_id") != record_id]
            save_local_enrollments(updated_list)

            # Delete from Supabase if configured
            cfg = load_config()
            client = SupabaseClient(cfg["supabase_url"], cfg["supabase_key"])
            if client.is_configured():
                client.delete_enrollment(record_id)

            self._send_json(200, {
                "success": True,
                "message": f"Enrollment {record_id} successfully removed."
            })
            return

        self._send_json(404, {"error": "Endpoint not found"})

def run_server():
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("", PORT), NatyalayaHandler) as httpd:
        print(f"============================================================")
        print(f" Natyalaya Bharatanatyam Dance Academy Server Running")
        print(f" Gurus: Vidhushi Keerthana Purshotham & Vidhushi Bhumika K")
        print(f" URL: http://localhost:{PORT}")
        print(f" Supabase Integration: Active (REST API & Local Fallback)")
        print(f"============================================================")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server gracefully...")

if __name__ == "__main__":
    run_server()
