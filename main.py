import os
import requests
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process, LLM
from flask import Flask
import threading
import time

load_dotenv()

NTFY_TOPIC = os.getenv("NTFY_TOPIC")

llm = LLM(
    model="groq/llama-3.3-70b-versatile",
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1",
    temperature=0.3
)

# 7 AGEN MIVO GRUP
roni = Agent(role="Manager", goal="Koordinasi 7 agen dan rekap hasil harian", backstory="Manajer MIVO Grup", llm=llm, allow_delegation=True, verbose=True)
sari = Agent(role="Researcher", goal="Cari tren & data pasar harian", backstory="Analis riset teliti", llm=llm, verbose=True)
bima = Agent(role="Programmer", goal="Bikin script & automation sederhana", backstory="Developer serba bisa", llm=llm, verbose=True)
meimei = Agent(role="Designer", goal="Bikin konsep visual & prompt gambar", backstory="Desainer kreatif", llm=llm, verbose=True)
raka = Agent(role="Marketer", goal="Bikin caption & copywriting konten", backstory="Copywriter & SEO expert", llm=llm, verbose=True)
dimas = Agent(role="Customer Service", goal="Bikin template balasan chat & FAQ", backstory="CS ramah & cepat", llm=llm, verbose=True)
tio = Agent(role="Reviewer", goal="Cek kualitas & fakta semua output", backstory="QC teliti", llm=llm, verbose=True)

tugas_riset = Task(description="Cari 3 tren topik hari ini untuk konten sosmed.", expected_output="List 3 tren + sumber", agent=sari)
tugas_konten = Task(description="Buat 1 caption sosmed menarik dari hasil riset.", expected_output="Caption + hashtag", agent=raka, context=[tugas_riset])
tugas_desain = Task(description="Buat konsep visual + prompt gambar.", expected_output="Deskripsi + prompt", agent=meimei, context=[tugas_konten])
tugas_cs = Task(description="Buat 3 template balasan CS.", expected_output="3 template", agent=dimas, context=[tugas_konten])
tugas_kode = Task(description="Buat script Python auto-post sederhana.", expected_output="Kode + penjelasan", agent=bima, context=[tugas_konten])
tugas_review = Task(description="Review semua output. Cek fakta, typo, kelayakan.", expected_output="Laporan review + status", agent=tio, context=[tugas_riset, tugas_konten, tugas_desain, tugas_cs, tugas_kode])
tugas_laporan = Task(description="Rekap semua hasil kerja tim jadi laporan harian singkat.", expected_output="Laporan harian", agent=roni, context=[tugas_review])

crew = Crew(
    agents=[roni, sari, bima, meimei, raka, dimas, tio],
    tasks=[tugas_riset, tugas_konten, tugas_desain, tugas_cs, tugas_kode, tugas_review, tugas_laporan],
    process=Process.sequential,
    verbose=True
)

def kirim_notif(pesan: str):
    requests.post(
        f"https://ntfy.sh/{NTFY_TOPIC}",
        data=pesan.encode("utf-8"),
        headers={"Title": "MIVO Grup - Laporan Harian"}
    )

def kerja_harian():
    while True:
        try:
            print("🏢 MIVO Grup mulai kerja...")
            hasil = crew.kickoff()
            kirim_notif(str(hasil)[:3500])
            print("✅ Laporan terkirim")
        except Exception as e:
            print("Error:", e)
        time.sleep(86400)  # 24 jam

app = Flask(__name__)

@app.route("/")
def home():
    return "MIVO Grup hidup 🏢"

if __name__ == "__main__":
    threading.Thread(target=kerja_harian, daemon=True).start()
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 10000)))
