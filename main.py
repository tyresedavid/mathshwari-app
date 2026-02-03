import streamlit as st
import anthropic
from PIL import Image
import base64
import io
import os
import json
from datetime import datetime
import random
import re

# --- MAGIC STORAGE ---
USER_DB = "user_data.json"
DB_FILE = "math_diary.json"

def load_users():
    if os.path.exists(USER_DB):
        try:
            with open(USER_DB, "r") as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_user_progress(username, score, level):
    users = load_users()
    users[username] = {"score": score, "level": level, "last_seen": str(datetime.now())}
    with open(USER_DB, "w") as f:
        json.dump(users, f)

def load_all_adventures():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r") as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_adventure(username, session_id, history_item):
    adventures = load_all_adventures()
    user_key = f"{username}_{session_id}"
    if user_key not in adventures:
        adventures[user_key] = []
    adventures[user_key].append(history_item)
    with open(DB_FILE, "w") as f:
        json.dump(adventures, f)

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================

st.set_page_config(
    page_title="🌟 MathShwari - Math is FUN!",
    page_icon="🧮",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# SESSION STATE - Track Progress & Achievements
# ============================================================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:
    st.markdown('<div class="logo-container">', unsafe_allow_html=True)
    st.markdown('<div class="creator-badge">Tyresethe1st presents</div>', unsafe_allow_html=True)
    st.markdown('<h1 class="main-title">🔐 MAGIC PORTAL</h1>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">Enter your Wizard Name to start!</p>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    
    user_input = st.text_input("Wizard Name:", placeholder="e.g. Harry Potter")
    if st.button("✨ OPEN PORTAL ✨"):
        if user_input:
            st.session_state.logged_in = True
            st.session_state.username = user_input
            # Load or Create User
            users = load_users()
            if user_input not in users:
                save_user_progress(user_input, 0, "Novice")
            st.rerun()
    st.stop()

username = st.session_state.username
users = load_users()
user_info = users.get(username, {"score": 0, "level": "Novice"})

if 'session_id' not in st.session_state:
    st.session_state.session_id = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

if 'questions_solved' not in st.session_state:
    st.session_state.questions_solved = 0
if 'streak' not in st.session_state:
    st.session_state.streak = 0
if 'badges' not in st.session_state:
    st.session_state.badges = []
if 'points' not in st.session_state:
    st.session_state.points = user_info["score"]

# ============================================================================
# IMAGE HELPERS
# ============================================================================

def get_base64_of_bin_file(bin_file):
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()

def get_img_with_href(local_img_path):
    img_format = os.path.splitext(local_img_path)[-1].replace('.', '')
    bin_str = get_base64_of_bin_file(local_img_path)
    return f'data:image/{img_format};base64,{bin_str}'

# ============================================================================
# FUN ANIMATIONS & EFFECTS
# ============================================================================

def celebrate():
    """Trigger celebration effects"""
    st.balloons()
    st.session_state.points += 5 # Standard point gain
    st.session_state.questions_solved += 1
    
    # Update score and ranking
    new_score = st.session_state.points
    new_level = "Novice"
    if new_score > 150:
        new_level = "Wizard"
    elif new_score > 50:
        new_level = "Apprentice"
    
    save_user_progress(st.session_state.username, new_score, new_level)
    
    # Check for new badges
    if st.session_state.questions_solved == 1 and "First Step" not in st.session_state.badges:
        st.session_state.badges.append("First Step")
        st.success("🏆 NEW BADGE: First Step! You solved your first problem!")
    
    if st.session_state.questions_solved == 5 and "Math Explorer" not in st.session_state.badges:
        st.session_state.badges.append("Math Explorer")
        st.success("🏆 NEW BADGE: Math Explorer! 5 problems solved!")
    
    if st.session_state.questions_solved == 10 and "Math Warrior" not in st.session_state.badges:
        st.session_state.badges.append("Math Warrior")
        st.success("🏆 NEW BADGE: Math Warrior! 10 problems conquered!")

# ============================================================================
# SUPER COLORFUL CSS STYLING
# ============================================================================

logo_html = ""
if os.path.exists("assets/logo.png"):
    logo_url = get_img_with_href("assets/logo.png")
    logo_html = f'<div style="text-align: center;"><img src="{logo_url}" width="400"></div>'

st.markdown(f"""
<style>
    /* ANIMATED RAINBOW BACKGROUND */
    @keyframes rainbow {{
        0% {{ background-position: 0% 50%; }}
        50% {{ background-position: 100% 50%; }}
        100% {{ background-position: 0% 50%; }}
    }}
    
    .stApp {{
        background: linear-gradient(
            -45deg, 
            #FF6B9D, #C44569, #FFA07A, #FFD93D, 
            #6BCF7F, #4D96FF, #9D84B7, #FF6B9D
        );
        background-size: 400% 400%;
        animation: rainbow 15s ease infinite;
        font-family: 'Comic Sans MS', 'Chalkboard SE', 'Marker Felt', cursive;
    }}
    
    .stApp > header {{
        background-color: transparent;
    }}
    
    /* FLOATING STARS BACKGROUND */
    .stApp::before {{
        content: "";
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background-image: 
            radial-gradient(2px 2px at 20% 30%, white, transparent),
            radial-gradient(2px 2px at 60% 70%, white, transparent),
            radial-gradient(1px 1px at 50% 50%, white, transparent),
            radial-gradient(1px 1px at 80% 10%, white, transparent),
            radial-gradient(2px 2px at 90% 60%, white, transparent),
            radial-gradient(1px 1px at 33% 80%, white, transparent);
        background-size: 200% 200%;
        opacity: 0.4;
        animation: twinkle 3s ease-in-out infinite;
        pointer-events: none;
    }}
    
    @keyframes twinkle {{
        0%, 100% {{ opacity: 0.3; }}
        50% {{ opacity: 0.6; }}
    }}
    
    /* LOGO CONTAINER */
    .logo-container {{
        text-align: center;
        padding: 20px;
        margin-bottom: 20px;
        background: rgba(255, 255, 255, 0.15);
        backdrop-filter: blur(10px);
        border-radius: 30px;
        border: 4px solid rgba(255, 255, 255, 0.3);
        box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
    }}
    
    .main {{
        background: rgba(255, 255, 255, 0.15);
        backdrop-filter: blur(10px);
        padding: 2.5rem;
        border-radius: 30px;
        margin: 1.5rem;
        border: 4px solid rgba(255, 255, 255, 0.3);
    }}
    
    /* TYRESETHE1ST BRANDING */
    .creator-badge {{
        display: inline-block;
        background: linear-gradient(135deg, #FFD700, #FFA500);
        color: #000 !important;
        padding: 10px 30px;
        border-radius: 50px;
        font-size: 20px;
        font-weight: bold;
        text-transform: uppercase;
        letter-spacing: 2px;
        box-shadow: 0 5px 15px rgba(0,0,0,0.3);
        margin-bottom: 15px;
        border: 3px solid #FF6B00;
        animation: pulse 2s ease-in-out infinite;
    }}
    
    @keyframes pulse {{
        0%, 100% {{ transform: scale(1); }}
        50% {{ transform: scale(1.05); }}
    }}
    
    /* MAIN TITLE */
    .main-title {{
        font-size: 72px;
        font-weight: 900;
        background: linear-gradient(45deg, #FF6B9D, #4D96FF, #6BCF7F, #FFD93D);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        text-shadow: 3px 3px 6px rgba(0,0,0,0.2);
        margin: 10px 0;
        animation: rainbow-text 3s ease infinite;
        letter-spacing: 3px;
        text-align: center;
    }}
    
    @keyframes rainbow-text {{
        0% {{ filter: hue-rotate(0deg); }}
        100% {{ filter: hue-rotate(360deg); }}
    }}
    
    /* SUBTITLE */
    .subtitle {{
        font-size: 28px;
        color: white !important;
        font-weight: bold;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        margin-bottom: 10px;
        text-align: center;
    }}
    
    /* MASCOT CONTAINER */
    .mascot {{
        font-size: 100px;
        animation: bounce 2s ease infinite;
        display: inline-block;
    }}
    
    @keyframes bounce {{
        0%, 100% {{ transform: translateY(0); }}
        50% {{ transform: translateY(-20px); }}
    }}
    
    /* ALL TEXT WHITE AND READABLE */
    h1, h2, h3, h4, h5, h6, p, span, div, label {{
        color: white !important;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.5) !important;
    }}
    
    /* GIANT COLORFUL BUTTONS */
    .stButton>button {{
        background: linear-gradient(135deg, #FF6B00 0%, #FFD93D 100%) !important;
        color: white !important;
        font-size: 32px !important;
        font-weight: 900 !important;
        padding: 25px 50px !important;
        border-radius: 25px !important;
        border: 5px solid #FF3366 !important;
        box-shadow: 0 10px 30px rgba(255, 51, 102, 0.5) !important;
        text-transform: uppercase !important;
        letter-spacing: 2px !important;
        transition: all 0.3s ease !important;
        width: 100% !important;
        margin: 15px 0 !important;
        cursor: pointer !important;
    }}
    
    .stButton>button:hover {{
        transform: translateY(-8px) scale(1.05) !important;
        box-shadow: 0 15px 40px rgba(255, 51, 102, 0.8) !important;
        background: linear-gradient(135deg, #FFD93D 0%, #FF6B00 100%) !important;
    }}
    
    .stButton>button:active {{
        transform: translateY(-2px) scale(0.98) !important;
    }}
    
    /* INPUT BOXES - FUN STYLE */
    .stTextArea textarea, .stTextInput input {{
        background: rgba(255, 255, 255, 0.9) !important;
        border: 4px solid #FF6B9D !important;
        border-radius: 20px !important;
        font-size: 32px !important; /* Huge font size */
        padding: 20px !important;
        color: #000 !important;
        font-weight: 900 !important; /* Extra bold */
        font-family: 'Comic Sans MS', cursive, sans-serif !important; /* Unified font */
        box-shadow: inset 0 4px 8px rgba(0,0,0,0.1) !important;
    }}
    
    .stTextArea textarea:focus, .stTextInput input:focus {{
        border-color: #4D96FF !important;
        box-shadow: 0 0 20px rgba(77, 150, 255, 0.5) !important;
    }}
    
    /* FILE UPLOADER - COLORFUL */
    .stFileUploader {{
        background: rgba(255, 255, 255, 0.2) !important;
        border: 5px dashed #FFD93D !important;
        border-radius: 25px !important;
        padding: 30px !important;
        backdrop-filter: blur(10px) !important;
    }}
    
    .stFileUploader:hover {{
        border-color: #6BCF7F !important;
        background: rgba(107, 207, 127, 0.2) !important;
    }}
    
    /* SUCCESS/INFO BOXES - GAME STYLE */
    .stSuccess, .stInfo, .stWarning, .stAlert {{
        background: rgba(255, 255, 255, 0.25) !important;
        backdrop-filter: blur(10px) !important;
        border-radius: 20px !important;
        border: 3px solid white !important;
        padding: 20px !important;
        font-size: 18px !important;
        box-shadow: 0 8px 16px rgba(0,0,0,0.2) !important;
    }}

    .stAlert p, .stAlert div, .stAlert span {{
        color: white !important;
    }}
    
    /* ACHIEVEMENT BADGE */
    .achievement-badge {{
        display: inline-block;
        background: linear-gradient(135deg, #FFD700, #FFA500);
        color: #000 !important;
        padding: 8px 20px;
        border-radius: 20px;
        font-size: 16px;
        font-weight: bold;
        margin: 5px;
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
        border: 2px solid #FF6B00;
    }}
    
    /* POINTS DISPLAY */
    .points-display {{
        background: linear-gradient(135deg, #4D96FF, #9D84B7);
        color: white !important;
        padding: 15px 30px;
        border-radius: 50px;
        font-size: 24px;
        font-weight: bold;
        display: inline-block;
        box-shadow: 0 6px 12px rgba(0,0,0,0.3);
        border: 3px solid white;
    }}
    
    /* SIDEBAR */
    section[data-testid="stSidebar"] {{
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
    }}
    
    /* METRIC CARDS */
    [data-testid="stMetricValue"] {{
        font-size: 48px !important;
        color: #FFD700 !important;
        font-weight: 900 !important;
        text-shadow: 3px 3px 6px rgba(0,0,0,0.3) !important;
    }}
    
    /* MOBILE OPTIMIZATIONS */
    @media (max-width: 768px) {{
        .main-title {{
            font-size: 48px !important;
        }}
        
        .creator-badge {{
            font-size: 14px !important;
            padding: 8px 20px !important;
        }}
        
        .stButton>button {{
            font-size: 24px !important;
            padding: 20px 30px !important;
        }}
        
        .mascot {{
            font-size: 60px !important;
        }}
    }}
</style>
""", unsafe_allow_html=True)

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_random_encouragement():
    """Random encouraging messages for kids"""
    messages = [
        "You're a Math superstar! 🌟",
        "Wow! You're getting smarter! 🧠",
        "Keep going, champion! 🏆",
        "Math ninja in training! 🥷",
        "You're on fire! 🔥",
        "Amazing work! 🎉",
        "You're unstoppable! 💪",
        "Math genius alert! 🚨",
        "You're crushing it! 💥",
        "Super proud of you! ❤️"
    ]
    return random.choice(messages)

def solve_math_problem(question_text=None, image_base64=None):
    """
    Solve math problem with extra fun for kids
    """
    try:
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        
        if not api_key:
            return {
                'success': False,
                'error': 'Oops! Teacher needs to add the magic key! 🔑'
            }
        
        client = anthropic.Anthropic(api_key=api_key)
        
        message_content = []
        
        if image_base64:
            message_content.append({
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": "image/jpeg",
                    "data": image_base64
                }
            })
        
        prompt = f"""You are MathShwari the Super Math Lion 🦁 - the FRIENDLIEST, most ENCOURAGING Math tutor for Kenyan kids (Class 4-8).

THE TASK:
Solve the math problem provided by the student.

QUESTION TO SOLVE:
{question_text if question_text else "Please look at the attached image and solve the math problem shown in it."}

RULES FOR YOUR RESPONSE:
1. ONLY solve the specific question provided. DO NOT make up your own questions.
2. Use LOTS of emojis (⭐🎉🚀🏆💪)
3. Be SUPER encouraging (like a best friend helping)
4. Use simple words (Class 4-8 level)
5. Make it FUN - use examples kids love (football, video games, sweets, etc.)
6. Mix English and Kiswahili naturally
7. Sound EXCITED about Math!
8. NO CODE in the response. Only text and math.

FORMAT:

**🎯 SWALI (THE CHALLENGE):**
[Restate the user's question clearly]

**🗺️ MADA (QUEST TYPE):**
[Topic name]

**⚡ HATUA KWA HATUA (POWER MOVES):**
[Step-by-step breakdown]

**🎉 JIBU (VICTORY!):**
✨✨✨ **[FINAL ANSWER IN BIG NUMBERS]** ✨✨✨

**🎮 WHY THIS WORKS:**
[Fun explanation for why the math works]

**📝 JARIBU HILI (NEXT LEVEL CHALLENGE):**
[One similar problem for the student to try]"""

        message_content.append({
            "type": "text",
            "text": prompt
        })
        
        # ✅ CORRECT MODEL NAME HERE:
        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=2500,
            temperature=0.8,
            messages=[{
                "role": "user",
                "content": message_content
            }]
        )
        
        response_text = ""
        for block in message.content:
            if hasattr(block, 'text'):
                response_text += block.text
        
        return {
            'success': True,
            'response': response_text
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

# ============================================================================
# MAIN APP
# ============================================================================

# Header
st.markdown(logo_html, unsafe_allow_html=True)
st.markdown('<div class="logo-container">', unsafe_allow_html=True)
st.markdown('<div class="creator-badge">Tyresethe1st presents</div>', unsafe_allow_html=True)
st.markdown('<h1 class="main-title">🌟 MATHSHWARI 🌟</h1>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Math Help for Super Students! 🇰🇪</p>', unsafe_allow_html=True)
st.markdown('<div class="mascot">🦁</div>', unsafe_allow_html=True)
st.markdown('</div>', unsafe_allow_html=True)

# Progress Sidebar
with st.sidebar:
    st.markdown(f'<h1 style="color: gold !important; font-size: 28px !important; font-weight: 900 !important; text-align: center;">🧙‍♂️ {username}</h1>', unsafe_allow_html=True)
    st.markdown(f'<p style="text-align: center; color: white; font-weight: bold;">Rank: {user_info.get("level", "Novice")}</p>', unsafe_allow_html=True)
    
    # Progress Bar to next level
    current_score = st.session_state.points
    if current_score <= 50:
        next_goal = 50
        level_label = "Apprentice"
    elif current_score <= 150:
        next_goal = 150
        level_label = "Wizard"
    else:
        next_goal = current_score # Max level
        level_label = "Master Wizard"
    
    progress = min(current_score / next_goal, 1.0) if next_goal > 0 else 1.0
    st.sidebar.progress(progress, text=f"Path to {level_label}")

    if st.sidebar.button("🚪 Log Out"):
        st.session_state.logged_in = False
        st.rerun()

    st.markdown("---")
    st.markdown('<h1 style="color: gold !important; font-size: 24px !important; font-weight: 900 !important; text-align: center;">📖 MATH DIARY</h1>', unsafe_allow_html=True)
    
    if st.button("➕ Start New Quest"):
        st.session_state.session_id = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        st.rerun()
        
    st.markdown("---")
    st.markdown("### 📜 YOUR PAST QUESTS")
    all_history = load_all_adventures()
    # Filter for current user
    user_prefix = f"{username}_"
    user_history = {k: v for k, v in all_history.items() if k.startswith(user_prefix)}
    
    for full_key in sorted(user_history.keys(), reverse=True):
        display_name = full_key.replace(user_prefix, "")
        if st.button(f"Quest: {display_name}"):
            st.session_state.session_id = display_name
            st.info(f"Viewing history for {display_name}")

    st.markdown("---")
    st.markdown("### 🏆 YOUR PROGRESS")
    st.metric("Questions Solved", st.session_state.questions_solved)
    st.metric("Magic Points", st.session_state.points)
    
    st.markdown("---")
    st.markdown("### 🏅 BADGES")
    if not st.session_state.badges:
        st.write("Solve problems to earn badges!")
    else:
        for badge in st.session_state.badges:
            st.markdown(f'<div class="achievement-badge">🏅 {badge}</div>', unsafe_allow_html=True)

# Main Interaction Area
st.info(f"👋 **{get_random_encouragement()}** Upload a photo or type your question below!")

col1, col2 = st.columns(2)

with col1:
    st.markdown("### 📸 Snap a Photo!")
    uploaded_file = st.file_uploader(
        "Upload your homework photo:",
        type=['jpg', 'jpeg', 'png'],
        help="Take a clear photo of your question"
    )
    
    if uploaded_file:
        image = Image.open(uploaded_file)
        st.image(image, caption="Your Question", use_container_width=True)
    else:
        image = None

with col2:
    st.markdown("### ✍️ Type it Out!")
    typed_question = st.text_area(
        "Write your question here:",
        placeholder="Example: 3/4 + 2/5 ni ngapi?\nOr: What is 25% of 80?",
        height=200
    )

st.markdown("---")

if st.button("🚀 GET MAGIC ANSWER! 🚀", type="primary"):
    
    if not uploaded_file and not typed_question:
        st.warning("⚠️ Please snap a photo OR type your question!")
    else:
        img_base64 = None
        if uploaded_file and image:
            buffered = io.BytesIO()
            if image.mode in ('RGBA', 'P'):
                display_image = image.convert('RGB')
            else:
                display_image = image
            display_image.save(buffered, format="JPEG")
            img_base64 = base64.b64encode(buffered.getvalue()).decode()
        
        with st.spinner("🦁 MathShwari is thinking hard... (Analyzing...)"):
            result = solve_math_problem(
                question_text=typed_question,
                image_base64=img_base64
            )
            
            if result['success']:
                # CELEBRATION!
                celebrate()
                
                # SAVE TO DIARY
                save_adventure(st.session_state.username, st.session_state.session_id, {
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "question": typed_question or "[Image Question]",
                    "answer": result['response']
                })
                
                # SHOW SOLUTION IN COLORFUL BOX
                st.markdown("---")
                st.markdown("""
                <div style='background: linear-gradient(135deg, #FF1493, #4D96FF); 
                            padding: 40px; border-radius: 35px; border: 8px solid #FFD700; 
                            box-shadow: 0 15px 45px rgba(0,0,0,0.4); text-align: center;'>
                    <h2 style='color: #000000 !important; font-size: 56px !important; font-weight: 900 !important; 
                               text-shadow: 4px 4px 12px rgba(255,255,255,0.8) !important; margin: 0; display: block !important;
                               font-family: "Comic Sans MS", cursive, sans-serif !important;'>
                        ✨ VICTORY! HERE IS YOUR ANSWER! ✨
                    </h2>
                </div>
                """, unsafe_allow_html=True)
                
                # GIANT READABLE TEXT FOR THE SOLUTION (Sparky's Magic Machine Style Card)
                # Using a slightly darker background for better contrast and explicit black text
                st.markdown(f"""
                <div style='background-color: #FFDEE9 !important;
                            background-image: linear-gradient(0deg, #FFDEE9 0%, #B5FFFC 100%) !important;
                            padding: 40px !important; border-radius: 30px !important; border: 8px solid #FF69B4 !important; 
                            margin-top: 30px !important; box-shadow: 10px 10px 5px rgba(0,0,0,0.2) !important;'>
                    <div style='font-size: 48px !important; color: #000000 !important; line-height: 1.4 !important; 
                                font-weight: 900 !important; font-family: "Comic Sans MS", cursive, sans-serif !important;
                                text-align: left !important; word-wrap: break-word !important;
                                text-shadow: none !important;'>
                        {result['response']}
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # ENCOURAGEMENT
                st.success(f"🎉 {get_random_encouragement()}")
                
                # Feedback/Action Row
                st.markdown("---")
                col_a, col_b = st.columns(2)
                
                with col_a:
                    if st.button("📥 Save this Solution"):
                        download_text = f"""MathShwari Solution 🦁
Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}

QUESTION:
{typed_question or '[Image Question]'}

SOLUTION:
{result['response']}

Keep up the great work! 🌟
"""
                        st.download_button(
                            "💾 Download File",
                            download_text,
                            file_name=f"math_victory_{datetime.now().strftime('%Y%m%d_%H%M')}.txt"
                        )
                
                with col_b:
                    st.write("Ready for the next one? 🚀")
            else:
                st.error(f"⚠️ {result['error']}")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: white;'>
    <h3>🌟 Math is Your Superpower! 🌟</h3>
    <p>Made with ❤️ by Tyresethe1st for Kenyan Students 🇰🇪</p>
    <p>📱 WhatsApp: <b>0793530375</b> | 📧 Email: <b>trapkidhuncho@icloud.com</b></p>
</div>
""", unsafe_allow_html=True)
