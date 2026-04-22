import streamlit as st
import random
import json
import os
from google import genai
from datetime import datetime

# --- CONFIG & AI ---
st.set_page_config(page_title="HARDCORE CHAOS", page_icon="💀", layout="centered")
API_KEY = "YOUR_GEMINI_API_KEY"
client = genai.Client(api_key=API_KEY)

# Custom Neon CSS
st.markdown("""
    <style>
    .main { background-color: #0e1117; color: #00ff41; }
    .stButton>button { 
        width: 100%; border-radius: 20px; height: 3em; 
        background-color: #ff0055; color: white; font-weight: bold;
        border: none; box-shadow: 0 0 15px #ff0055;
    }
    .stMetric { background-color: #1a1c23; padding: 15px; border-radius: 10px; border: 1px solid #00ff41; }
    </style>
    """, unsafe_allow_html=True)

def ai_call(prompt):
    try:
        res = client.models.generate_content(model="gemini-2.0-flash", contents=prompt)
        return res.text
    except: return "The void stares back in silence."

# --- DATA PERSISTENCE ---
SAVE_FILE = "active_vessel.json"
GRAVEYARD_FILE = "graveyard.json"

def save_json(data, filename):
    with open(filename, "w") as f: json.dump(data, f)

def load_json(filename):
    if os.path.exists(filename):
        with open(filename, "r") as f: return json.load(f)
    return None

# --- CORE LOGIC ---
if 'p' not in st.session_state:
    saved = load_json(SAVE_FILE)
    if saved:
        st.session_state.p = saved
    else:
        # Create New Character
        races = ["Neon-Wraith", "Titanium-Hulk", "Data-Siphon", "Bio-Sludge"]
        jobs = ["Scrap-King", "Neural-Glitcher", "Oxygen-Thief", "Void-Janitor"]
        st.session_state.p = {
            "name": f"Unit-{random.randint(100,999)}",
            "race": random.choice(races), "job": random.choice(jobs),
            "hp": 30, "max_hp": 30, "lvl": 1, "xp": 0,
            "stats": {"STR": random.randint(1,10), "LUK": random.randint(1,20)},
            "log": ["🧬 Vessel Synced. Survive or be recycled."], "alive": True
        }
        save_json(st.session_state.p, SAVE_FILE)

p = st.session_state.p

# --- GAME UI ---
st.title("🔗 HARDCORE CHAOS ENGINE")

if p['alive']:
    # Stats Header
    col1, col2 = st.columns(2)
    col1.metric("❤️ VITALITY", f"{p['hp']}/{p['max_hp']}")
    col2.metric("🍀 DESTINY (LUK)", p['stats']['LUK'])
    
    st.write(f"**Identity:** {p['race']} {p['job']} | **Level:** {p['lvl']}")
    
    # The ONLY button allowed
    if st.button("🔴 ADVANCE (NO ESCAPE)"):
        roll = random.random()
        if roll < 0.4: # Battle
            dmg = random.randint(5, 12)
            p['hp'] -= dmg
            p['xp'] += 20
            p['log'].append(f"⚔️ {ai_call(f'Brutal combat for a {p[ "race" ]}')} (-{dmg} HP)")
        elif roll < 0.7: # Random Gacha
            boost = random.randint(1,3)
            p['stats']['LUK'] += boost
            p['log'].append(f"💎 GACHA: Destiny increased by +{boost}!")
        else: # Narrative
            p['log'].append(f"🌀 {ai_call('Strange discovery in the void')}")
        
        if p['xp'] >= 60:
            p['lvl'] += 1; p['xp'] = 0; p['max_hp'] += 10; p['hp'] = p['max_hp']
            st.balloons()
        
        if p['hp'] <= 0: p['alive'] = False
        save_json(p, SAVE_FILE)
        st.rerun()

    for m in reversed(p['log'][-3:]): st.info(m)

else:
    # --- DEATH & GRAVEYARD ---
    st.error(f"💀 {p['name']} HAS PERISHED.")
    tombstone = ai_call(f"Write a 1-sentence funny epitaph for a {p['race']} {p['job']}.")
    st.subheader(tombstone)
    
    if st.button("RECYCLE SOUL (NEW CHARACTER)"):
        # Add to Global Graveyard
        graveyard = load_json(GRAVEYARD_FILE) or []
        graveyard.append({"name": p['name'], "lvl": p['lvl'], "cause": tombstone})
        save_json(graveyard, GRAVEYARD_FILE)
        
        # Wipe current save
        if os.path.exists(SAVE_FILE): os.remove(SAVE_FILE)
        del st.session_state.p
        st.rerun()

# --- THE GLOBAL GRAVEYARD ---
st.divider()
st.subheader("📜 THE GLOBAL GRAVEYARD")
dead_list = load_json(GRAVEYARD_FILE)
if dead_list:
    for d in reversed(dead_list[-5:]):
        st.text(f"Lvl {d['lvl']} | {d['name']}: {d['cause']}")