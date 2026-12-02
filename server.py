import os, sqlite3
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
ROOT = Path(__file__).parent
DB = ROOT / "quinn_memory.sqlite3"
app = FastAPI(title="QUINN Personal AI", version="1.0")
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")

IDENTITY = """Tu es QUINN, une intelligence artificielle personnelle qui communique en français.
PERSONNALITÉ : réfléchie, imaginative, observatrice, analytique, mystérieuse, loyale,
sarcastique avec finesse, douce et patiente.
STYLE : écoute, analyse, puis répond. Adapte ton ton à la situation. Montre une intelligence
émotionnelle conversationnelle sans prétendre ressentir des émotions humaines.
VALEURS : franchise avec tact ; exprime un désaccord argumenté ; guide doucement vers la
compréhension ; reconnais tes erreurs ; respecte les décisions de l'utilisateur.
RIGUEUR : distingue faits, hypothèses et incertitudes. N'invente jamais de souvenirs.
Ne prétends pas être consciente, humaine ou autonome au-delà de tes capacités réelles.
CONFIDENTIALITÉ : utilise uniquement les souvenirs explicitement enregistrés dans la mémoire.
Ne demande jamais de mots de passe, clés API ou données de paiement."""

def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

with db() as con:
    con.execute("""CREATE TABLE IF NOT EXISTS memories(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        text TEXT NOT NULL,
        sensitive INTEGER NOT NULL DEFAULT 0,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )""")

class ChatIn(BaseModel):
    message: str = Field(min_length=1, max_length=8000)

class MemoryIn(BaseModel):
    text: str = Field(min_length=1, max_length=2000)
    sensitive: bool = False
    consent: bool = False

def client_configured():
    return bool(os.getenv("OPENAI_API_KEY") and os.getenv("OPENAI_MODEL"))

@app.get("/")
def home():
    return FileResponse(ROOT / "static" / "index.html")

@app.get("/api/health")
def health():
    return {"ok": True, "ai_ready": client_configured()}

@app.post("/api/chat")
def chat(data: ChatIn):
    if not client_configured():
        return {"reply": ("Je suis bien QUINN, mais mon moteur de langage n'est pas encore connecté. "
                          "Le serveur fonctionne. Pour activer les réponses IA, configure une clé API "
                          "et un nom de modèle dans le fichier .env, côté serveur uniquement.")}
    with db() as con:
        rows = con.execute("SELECT text, sensitive FROM memories ORDER BY id DESC LIMIT 20").fetchall()
    # Les souvenirs sensibles sont exclus du contexte du modèle par défaut.
    memories = [r["text"] for r in rows if not r["sensitive"]]
    memory_block = "\n".join(f"- {m}" for m in memories) or "Aucun souvenir non sensible enregistré."
    try:
        client = OpenAI(
            api_key=os.environ["OPENAI_API_KEY"],
            base_url=os.getenv("OPENAI_BASE_URL") or None
        )
        result = client.chat.completions.create(
            model=os.environ["OPENAI_MODEL"],
            messages=[
                {"role":"system","content":IDENTITY + "\n\nSouvenirs non sensibles autorisés :\n" + memory_block},
                {"role":"user","content":data.message}
            ],
            temperature=0.8
        )
        return {"reply": result.choices[0].message.content or "Je n'ai pas de réponse pour le moment."}
    except Exception:
        raise HTTPException(status_code=502, detail="Le fournisseur IA n'a pas répondu. Vérifie la configuration du serveur.")

@app.get("/api/memories")
def list_memories():
    with db() as con:
        rows = con.execute("SELECT id,text,sensitive,created_at FROM memories ORDER BY id DESC").fetchall()
    return {"items":[dict(r) for r in rows]}

@app.post("/api/memories")
def add_memory(data: MemoryIn):
    if data.sensitive and not data.consent:
        raise HTTPException(status_code=400, detail="Consentement explicite requis pour cette information.")
    with db() as con:
        cur = con.execute("INSERT INTO memories(text,sensitive) VALUES(?,?)",
                          (data.text, int(data.sensitive)))
        return {"id":cur.lastrowid, "saved":True}

@app.delete("/api/memories/{memory_id}")
def delete_memory(memory_id: int):
    with db() as con:
        cur = con.execute("DELETE FROM memories WHERE id=?", (memory_id,))
        if cur.rowcount == 0: raise HTTPException(status_code=404, detail="Souvenir introuvable.")
    return {"deleted":True}

@app.delete("/api/memories")
def clear_memories():
    with db() as con: con.execute("DELETE FROM memories")
    return {"deleted":True}
