import streamlit as st
import os
import re
import pypdf
from google import genai
from google.genai import types
from google.genai.errors import APIError
from dotenv import load_dotenv

# Load local .env files if present
load_dotenv()

# --- Page Configuration ---
st.set_page_config(
    page_title="E-Commerce Exports Assistant",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# --- Theme Toggle Pattern ---
if "theme" not in st.session_state:
    st.session_state.theme = "light"

def toggle_theme():
    st.session_state.theme = "dark" if st.session_state.theme == "light" else "light"

IS_DARK = st.session_state.theme == "dark"

# --- Inject CSS Design System ---
# Use the zinc-based color palette from the shared design system
bg_color = "#09090b" if IS_DARK else "#ffffff"
bg_subtle = "#0c0c0f" if IS_DARK else "#f9fafb"
card_color = "#0c0c0f" if IS_DARK else "#ffffff"
card_hover = "#131316" if IS_DARK else "#f4f4f5"
border_color = "#1e1e24" if IS_DARK else "#e4e4e7"
border_subtle = "#16161a" if IS_DARK else "#f0f0f2"
text_color = "#fafafa" if IS_DARK else "#09090b"
text_muted = "#71717a"
text_dim = "#52525b" if IS_DARK else "#a1a1aa"
accent_color = "#2563eb"
accent_muted = "rgba(37, 99, 235, 0.15)"
green_color = "#22c55e" if IS_DARK else "#16a34a"
green_muted = "rgba(34, 197, 94, 0.12)" if IS_DARK else "rgba(22, 163, 74, 0.08)"
red_color = "#ef4444" if IS_DARK else "#dc2626"
red_muted = "rgba(239, 68, 68, 0.12)" if IS_DARK else "rgba(220, 38, 38, 0.08)"
amber_color = "#f59e0b" if IS_DARK else "#d97706"
amber_muted = "rgba(245, 158, 11, 0.12)" if IS_DARK else "rgba(217, 119, 6, 0.08)"
shadow_style = "none" if IS_DARK else "0 1px 3px rgba(0,0,0,0.04), 0 1px 2px rgba(0,0,0,0.03)"

css_block = f"""
<style>
    /* Global Variables & App Setup */
    :root {{
        --bg: {bg_color};
        --bg-subtle: {bg_subtle};
        --card: {card_color};
        --card-hover: {card_hover};
        --border: {border_color};
        --border-subtle: {border_subtle};
        --text: {text_color};
        --text-muted: {text_muted};
        --text-dim: {text_dim};
        --accent: {accent_color};
        --accent-muted: {accent_muted};
        --green: {green_color};
        --green-muted: {green_muted};
        --red: {red_color};
        --red-muted: {red_muted};
        --amber: {amber_color};
        --amber-muted: {amber_muted};
        --shadow: {shadow_style};
        --radius: 10px;
    }}

    /* Hide Streamlit Chrome */
    header[data-testid="stHeader"], #MainMenu, footer, [data-testid="stToolbar"],
    [data-testid="stDecoration"], [data-testid="stStatusWidget"], .stDeployButton,
    div[data-testid="stSidebarCollapsedControl"] {{
        display: none !important;
    }}

    html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"], .main, .block-container, section[data-testid="stMain"] {{
        background-color: var(--bg) !important;
        color: var(--text) !important;
        font-family: 'DM Sans', -apple-system, sans-serif !important;
    }}

    .block-container {{
        padding: 2rem 2.5rem 3rem !important;
        max-width: 1360px !important;
    }}

    [data-testid="stHorizontalBlock"] {{
        gap: 1.25rem !important;
    }}

    /* Custom pill tabs navigation */
    button[data-baseweb="tab"] {{
        background: transparent !important;
        color: var(--text-muted) !important;
        font-size: 0.85rem !important;
        font-weight: 500 !important;
        padding: 0.55rem 1.1rem !important;
        border: 1px solid transparent !important;
        border-radius: 7px !important;
        transition: all 0.2s ease !important;
    }}
    button[data-baseweb="tab"]:hover {{
        color: var(--text) !important;
        background: var(--card-hover) !important;
    }}
    button[data-baseweb="tab"][aria-selected="true"] {{
        color: var(--text) !important;
        background: var(--card) !important;
        border-color: var(--border) !important;
        box-shadow: var(--shadow) !important;
    }}
    [data-baseweb="tab-highlight"], [data-baseweb="tab-border"] {{
        display: none !important;
    }}
    [data-baseweb="tab-list"] {{
        gap: 4px !important;
        background: var(--bg-subtle) !important;
        border: 1px solid var(--border) !important;
        border-radius: 10px !important;
        padding: 4px;
        margin-bottom: 1.5rem !important;
    }}

    /* Card Containers */
    .custom-card {{
        background: var(--card);
        border: 1px solid var(--border);
        border-radius: var(--radius);
        padding: 1.5rem;
        margin-bottom: 1rem;
        box-shadow: var(--shadow);
        transition: transform 0.2s ease, border-color 0.2s ease;
    }}
    .custom-card:hover {{
        border-color: var(--text-muted);
    }}

    /* Metric Cards */
    .metric-card {{
        background: var(--card);
        border: 1px solid var(--border);
        border-radius: var(--radius);
        padding: 1.25rem 1.4rem;
        box-shadow: var(--shadow);
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }}
    .metric-label {{
        font-size: 0.78rem;
        color: var(--text-muted);
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }}
    .metric-value {{
        font-size: 1.75rem;
        font-weight: 700;
        color: var(--text);
        letter-spacing: -0.03em;
        margin-top: 0.25rem;
    }}

    /* Custom Badges */
    .badge {{
        display: inline-block;
        padding: 2px 9px;
        border-radius: 6px;
        font-size: 0.72rem;
        font-weight: 500;
        line-height: 1.4;
    }}
    .badge-green {{ color: var(--green); background: var(--green-muted); }}
    .badge-red {{ color: var(--red); background: var(--red-muted); }}
    .badge-amber {{ color: var(--amber); background: var(--amber-muted); }}
    .badge-blue {{ color: var(--accent); background: var(--accent-muted); }}
    .badge-zinc {{ color: var(--text); background: var(--card-hover); border: 1px solid var(--border); }}

    /* Quick Links Grid */
    .link-grid {{
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
        gap: 1.25rem;
        margin-top: 1rem;
    }}
    
    /* Search Highlight style */
    .search-highlight {{
        background-color: var(--accent-muted);
        color: var(--text);
        font-weight: 600;
        padding: 0 2px;
        border-radius: 3px;
    }}

    /* Scrollable reader block */
    .reader-content {{
        font-family: 'DM Sans', sans-serif;
        font-size: 1rem;
        line-height: 1.6;
        white-space: pre-wrap;
        background: var(--bg-subtle);
        border: 1px solid var(--border);
        border-radius: var(--radius);
        padding: 1.5rem;
        height: 500px;
        overflow-y: auto;
    }}

    /* Chat bubble container */
    .chat-container {{
        display: flex;
        flex-direction: column;
        gap: 0.75rem;
        margin-bottom: 1rem;
        max-height: 480px;
        overflow-y: auto;
        padding-right: 5px;
    }}
    .chat-bubble {{
        padding: 0.85rem 1.1rem;
        border-radius: var(--radius);
        font-size: 0.925rem;
        line-height: 1.5;
        max-width: 80%;
    }}
    .chat-bubble-user {{
        align-self: flex-end;
        background: var(--accent);
        color: white;
        border-bottom-right-radius: 2px;
    }}
    .chat-bubble-model {{
        align-self: flex-start;
        background: var(--card-hover);
        color: var(--text);
        border: 1px solid var(--border);
        border-bottom-left-radius: 2px;
    }}
</style>
"""
st.markdown(css_block, unsafe_allow_html=True)


# --- Load and Cache Handbook Data ---
@st.cache_data
def get_cached_handbook():
    txt_path = "handbook_text.txt"
    pages = []
    full_text = ""
    
    if os.path.exists(txt_path):
        with open(txt_path, "r", encoding="utf-8") as f:
            content = f.read()
            full_text = content
            
        parts = content.split("=== PAGE ")
        for part in parts:
            if not part.strip():
                continue
            subparts = part.split(" ===\n", 1)
            if len(subparts) == 2:
                page_num = subparts[0].strip()
                page_text = subparts[1]
                pages.append({"number": int(page_num), "text": page_text})
        pages.sort(key=lambda x: x["number"])
    else:
        # Fallback to direct PDF parsing if text file is missing
        pdf_path = "ecomm_export_handbook_msme.pdf"
        if os.path.exists(pdf_path):
            try:
                reader = pypdf.PdfReader(pdf_path)
                for idx, page in enumerate(reader.pages):
                    text = page.extract_text()
                    pages.append({"number": idx + 1, "text": text})
                    full_text += f"=== PAGE {idx+1} ===\n{text}\n\n"
            except Exception as e:
                st.error(f"Error loading PDF: {e}")
                
    return pages, full_text

pages, full_handbook_text = get_cached_handbook()


# --- Session State Setup ---
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "api_key" not in st.session_state:
    st.session_state.api_key = os.environ.get("GEMINI_API_KEY", "")
if "lead_generation_output" not in st.session_state:
    st.session_state.lead_generation_output = {}
if "lead_buyer_inquiries" not in st.session_state:
    st.session_state.lead_buyer_inquiries = {}
if "checklist_state" not in st.session_state:
    # Initialize checklist steps
    st.session_state.checklist_state = {
        "entity": False,
        "pan": False,
        "bank_account": False,
        "gst_lut": False,
        "ad_code": False,
        "iec_code": False,
        "post_register": False,
        "dnk_link": False,
        "courier_partner": False,
        "eccs_register": False,
        "catalogue": False,
        "pricing_strategy": False,
        "checkout_account": False,
        "marketplace_onboard": False,
        # Dynamic product checklist placeholders
        "apeda_cert": False,
        "cdsco_lic": False,
        "epch_membership": False,
        "aepc_rcmc": False,
        "ayush_lic": False,
        "gjepc_rcmc": False
    }


# --- Layout Header ---
head_left, head_right = st.columns([8, 2])
with head_left:
    st.markdown(f"""
    <div style="margin-bottom: 1.5rem;">
        <span class="badge badge-zinc">OFFICIAL DGFT HANDBOOK COMPANION</span>
        <h1 style="margin: 0.25rem 0 0.15rem 0; font-size: 2rem; font-weight: 800; letter-spacing: -0.025em; color: var(--text);">
            E-Commerce Exports Assistant
        </h1>
        <p style="margin: 0; font-size: 0.875rem; color: var(--text-muted);">
            Helping Micro, Small, and Medium Enterprises (MSMEs) export Indian products globally.
        </p>
    </div>
    """, unsafe_allow_html=True)

with head_right:
    # Right align theme toggle button
    theme_label = "☀️ Light Mode" if IS_DARK else "🌙 Dark Mode"
    st.markdown('<div style="height: 10px;"></div>', unsafe_allow_html=True)
    st.button(theme_label, on_click=toggle_theme, use_container_width=True)


# --- Custom Helper Component functions ---
def render_metric_card(label, value):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)


# --- Main Tabbed Navigation ---
tab_reader, tab_advisor, tab_checklist, tab_leads, tab_resources = st.tabs([
    "📖 Read Handbook", 
    "💬 AI Advisor", 
    "📋 Export Checklist", 
    "🌍 Market & Leads",
    "🔗 Resources & Links"
])

# ==============================================================================
# TAB 1: READ HANDBOOK
# ==============================================================================
with tab_reader:
    r_col1, r_col2 = st.columns([3, 7])
    
    with r_col1:
        st.markdown('<h3 style="margin-top: 0; font-size: 1.15rem; font-weight: 600;">Reader Controls</h3>', unsafe_allow_html=True)
        
        # Content Search Bar
        search_query = st.text_input("🔍 Search handbook text", placeholder="e.g. Dak Niryat, GST, AD Code")
        
        # Highlight match or show page list
        selected_page_idx = 0
        if search_query.strip():
            matches = []
            for p in pages:
                if search_query.lower() in p["text"].lower():
                    matches.append(p)
            
            if matches:
                st.markdown(f'<span class="badge badge-green">{len(matches)} matching pages found</span>', unsafe_allow_html=True)
                st.markdown('<div style="height: 8px;"></div>', unsafe_allow_html=True)
                
                # Create buttons for matching pages
                for m in matches:
                    page_label = f"Page {m['number']}: {m['text'][:40].strip()}..."
                    if st.button(page_label, key=f"match_{m['number']}", use_container_width=True):
                        st.session_state.current_page = m['number']
            else:
                st.markdown('<span class="badge badge-red">No matches found</span>', unsafe_allow_html=True)
                st.markdown('<div style="height: 8px;"></div>', unsafe_allow_html=True)
        
        # Standard navigation drop down
        page_numbers = [p["number"] for p in pages]
        if "current_page" not in st.session_state:
            st.session_state.current_page = 1
            
        # Synchronize selectbox selection
        sb_selection = st.selectbox(
            "Go to Page", 
            options=page_numbers, 
            index=page_numbers.index(st.session_state.current_page) if st.session_state.current_page in page_numbers else 0,
            key="sb_page_selector"
        )
        st.session_state.current_page = sb_selection
        
        # Display outline/chapters summary
        st.markdown("""
        <div class="custom-card" style="margin-top: 1rem; padding: 1rem;">
            <h4 style="margin:0 0 0.5rem 0; font-size:0.85rem; text-transform:uppercase; color:var(--text-muted);">Handbook Outline</h4>
            <ul style="margin: 0; padding-left: 1.2rem; font-size: 0.8rem; color: var(--text); line-height: 1.5;">
                <li>Pages 1-3: Introduction & DGFT Initiatives</li>
                <li>Page 4: High Potential Sectors to Export</li>
                <li>Page 5: Regulatory Classification (Free/Restricted)</li>
                <li>Pages 6-8: When & Where to Sell (Diaspora & Events)</li>
                <li>Page 9: Pricing Strategies</li>
                <li>Page 10: Designing Catalogues</li>
                <li>Page 11: Mandatory Packaging & Documents</li>
                <li>Pages 12-14: Logistics (India Post & Couriers)</li>
                <li>Page 15-16: Claims, Refunds, Re-imports & Fees</li>
                <li>Pages 17-19: Payment Settlement & RBI Guidelines</li>
                <li>Page 20: Helpdesk & Support contacts</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
        # Quick download button
        pdf_file_path = "ecomm_export_handbook_msme.pdf"
        if os.path.exists(pdf_file_path):
            with open(pdf_file_path, "rb") as pdf_file:
                pdf_bytes = pdf_file.read()
            st.download_button(
                label="📥 Download Full PDF Handbook",
                data=pdf_bytes,
                file_name="Ecomm_Export_Handbook_MSME_DGFT.pdf",
                mime="application/pdf",
                use_container_width=True
            )

    with r_col2:
        # Load and show selected page content
        active_page = next((p for p in pages if p["number"] == st.session_state.current_page), None)
        
        if active_page:
            st.markdown(f'<h3 style="margin-top: 0; font-size: 1.15rem; font-weight: 600;">Page {active_page["number"]} of {len(pages)}</h3>', unsafe_allow_html=True)
            
            raw_text = active_page["text"]
            
            # If search is active, highlight the query matches
            if search_query.strip():
                # Escape special characters
                escaped_query = re.escape(search_query)
                # Case-insensitive replacement
                highlighted_text = re.sub(
                    f"({escaped_query})", 
                    r'<span class="search-highlight">\1</span>', 
                    raw_text, 
                    flags=re.IGNORECASE
                )
                st.markdown(f'<div class="reader-content" style="white-space: pre-wrap; font-size:0.95rem;">{highlighted_text}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="reader-content">{raw_text}</div>', unsafe_allow_html=True)
        else:
            st.info("No content loaded. Verify the handbook PDF has been downloaded successfully.")

# ==============================================================================
# TAB 2: AI ADVISOR (CHAT)
# ==============================================================================
with tab_advisor:
    st.markdown('<h3 style="margin-top: 0; font-size: 1.15rem; font-weight: 600;">Chat with the Handbook</h3>', unsafe_allow_html=True)
    
    # Check if Gemini key is set
    if not st.session_state.api_key:
        st.markdown("""
        <div class="custom-card" style="border-color: var(--amber);">
            <h4 style="margin: 0 0 0.5rem 0; color: var(--amber);">🔑 Gemini API Key Required</h4>
            <p style="margin: 0 0 1rem 0; font-size: 0.875rem;">
                To enable the AI Chatbot Assistant, please provide a Gemini API Key. 
                You can obtain a key for free from <a href="https://aistudio.google.com/" target="_blank">Google AI Studio</a>.
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        temp_key = st.text_input("Enter your Gemini API Key", type="password", key="ai_temp_key")
        if st.button("Connect AI Assistant", key="ai_connect_btn", use_container_width=True):
            if temp_key.strip():
                st.session_state.api_key = temp_key.strip()
                st.rerun()
    else:
        st.markdown(f"""
        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 1rem; padding: 0.5rem 1rem; background: var(--bg-subtle); border: 1px solid var(--border); border-radius: var(--radius);">
            <div style="display: flex; align-items: center; gap: 8px;">
                <span style="height: 8px; width: 8px; border-radius: 50%; background-color: var(--green); display: inline-block;"></span>
                <span style="font-size: 0.825rem; font-weight: 500;">Gemini AI Assistant connected</span>
            </div>
            <button style="border: none; background: transparent; color: var(--red); font-size: 0.78rem; font-weight: 500; cursor: pointer;" onclick="window.parent.location.reload();">
                Disconnect Key
            </button>
        </div>
        """, unsafe_allow_html=True)
        
        chat_container_placeholder = st.container()
        
        with chat_container_placeholder:
            bubbles_html = ""
            for msg in st.session_state.chat_history:
                bubble_class = f"chat-bubble-{msg['role']}"
                bubbles_html += f'<div class="chat-bubble {bubble_class}">{msg["text"]}</div>'
            st.markdown(f'<div class="chat-container">{bubbles_html}</div>', unsafe_allow_html=True)
            
        user_input = st.text_input("Type your question about e-commerce exports...", key="chat_input_text", placeholder="e.g. How do I register for an IEC code?")
        
        if st.button("Send", use_container_width=True) or (user_input and st.session_state.get("prev_input") != user_input):
            if user_input.strip():
                st.session_state.prev_input = user_input
                st.session_state.chat_history.append({"role": "user", "text": user_input})
                
                with st.spinner("AI is thinking..."):
                    try:
                        client = genai.Client(api_key=st.session_state.api_key)
                        
                        system_instruction = f"""You are an expert E-Commerce Exports Advisor for Indian MSMEs. 
Your goal is to help entrepreneurs, weavers, artisans, and small business owners understand the process of exporting goods from India via e-commerce.

Use the following official E-Commerce Exports Handbook text as your primary reference manual to answer queries accurately. Keep your answers practical, clear, and structured. 
If the information is not in the handbook, you may use your general knowledge of Indian exports, DGFT, customs, and logistics, but clearly indicate that it is general export advice and not directly from the handbook.

HANDBOOK TEXT:
{full_handbook_text}
"""
                        formatted_contents = []
                        for m in st.session_state.chat_history:
                            role = 'user' if m['role'] == 'user' else 'model'
                            formatted_contents.append({
                                'role': role,
                                'parts': [{'text': m['text']}]
                            })
                            
                        response = client.models.generate_content(
                            model='gemini-2.5-flash',
                            contents=formatted_contents,
                            config=types.GenerateContentConfig(
                                system_instruction=system_instruction,
                                temperature=0.2,
                            )
                        )
                        
                        st.session_state.chat_history.append({"role": "model", "text": response.text})
                    except APIError as e:
                        st.session_state.chat_history.append({"role": "model", "text": f"⚠️ Gemini API Error: {e.message}"})
                    except Exception as e:
                        st.session_state.chat_history.append({"role": "model", "text": f"⚠️ Connection error: {e}"})
                st.rerun()

        if st.session_state.chat_history:
            if st.button("🗑️ Clear Chat History"):
                st.session_state.chat_history = []
                st.rerun()

# ==============================================================================
# TAB 3: EXPORT CHECKLIST (WITH DYNAMIC DOCUMENTS)
# ==============================================================================
with tab_checklist:
    st.markdown('<h3 style="margin-top: 0; font-size: 1.15rem; font-weight: 600;">MSME Export Readiness Checklist</h3>', unsafe_allow_html=True)
    st.markdown("""
    Use this interactive roadmap to track your setup progress. The steps are mapped directly 
    from the regulatory and logistical processes described in the handbook.
    """, unsafe_allow_html=True)
    
    # PRODUCT SELECTOR FOR DYNAMIC DOCUMENT SUGGESTIONS
    st.markdown('<div class="custom-card" style="margin-top: 1rem; border-color: var(--accent);">', unsafe_allow_html=True)
    st.markdown('<h4 style="margin:0 0 0.5rem 0; font-size:0.9rem; font-weight:600; color:var(--accent);">📋 Dynamic Document Suggestion Engine</h4>', unsafe_allow_html=True)
    product_category = st.selectbox(
        "What type of product do you want to export?",
        options=[
            "Select Product Category...",
            "Textiles & Apparel (Handloom, Cotton, Garments)",
            "Handicrafts & Home Décor (Wooden, Stone, Metal art)",
            "Organic Foods, Spices & Agriculture",
            "Pharmaceuticals & Healthcare Drugs",
            "AYUSH & Herbal Health Products",
            "Gem & Jewellery (Semi-precious jewellery)",
            "General Goods (Engineering, Leather, Toys, etc.)"
        ],
        key="chk_product_category"
    )
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Calculate Completion Metrics
    base_tasks = [
        "entity", "pan", "bank_account", "gst_lut", "ad_code", "iec_code",
        "post_register", "dnk_link", "courier_partner", "eccs_register",
        "catalogue", "pricing_strategy", "checkout_account", "marketplace_onboard"
    ]
    
    # Determine dynamic tasks depending on product selected
    dynamic_tasks = []
    if "Organic" in product_category:
        dynamic_tasks = ["apeda_cert"]
    elif "Pharma" in product_category:
        dynamic_tasks = ["cdsco_lic"]
    elif "Handicrafts" in product_category:
        dynamic_tasks = ["epch_membership"]
    elif "Textiles" in product_category:
        dynamic_tasks = ["aepc_rcmc"]
    elif "AYUSH" in product_category:
        dynamic_tasks = ["ayush_lic"]
    elif "Jewellery" in product_category:
        dynamic_tasks = ["gjepc_rcmc"]
        
    all_current_tasks = base_tasks + dynamic_tasks
    completed_tasks = sum(1 for k in all_current_tasks if st.session_state.checklist_state.get(k, False))
    total_tasks = len(all_current_tasks)
    percent_complete = int((completed_tasks / total_tasks) * 100) if total_tasks > 0 else 0
    
    # Metrics Row
    m_col1, m_col2 = st.columns(2)
    with m_col1:
        render_metric_card("Tasks Completed", f"{completed_tasks} / {total_tasks}")
    with m_col2:
        render_metric_card("Readiness Progress", f"{percent_complete}%")
        
    st.markdown('<div style="height: 10px;"></div>', unsafe_allow_html=True)
    st.progress(completed_tasks / total_tasks)
    st.markdown('<div style="height: 20px;"></div>', unsafe_allow_html=True)
    
    # Checklist Sections
    st.markdown('<h4 style="font-size: 1rem; font-weight: 600; margin-bottom: 0.5rem;">Step 1: Foundational Setup (Firms & Banking)</h4>', unsafe_allow_html=True)
    st.session_state.checklist_state["entity"] = st.checkbox("Establish a business firm entity (Proprietorship, Partnership, LLP, etc.)", value=st.session_state.checklist_state["entity"])
    st.session_state.checklist_state["pan"] = st.checkbox("Obtain a Permanent Account Number (PAN) for the business entity", value=st.session_state.checklist_state["pan"])
    st.session_state.checklist_state["bank_account"] = st.checkbox("Open a Current Bank Account in the name of the firm", value=st.session_state.checklist_state["bank_account"])
    st.session_state.checklist_state["gst_lut"] = st.checkbox("Register for GSTIN and file for LUT (Letter of Undertaking) to enable tax-free exports", value=st.session_state.checklist_state["gst_lut"])
    st.session_state.checklist_state["ad_code"] = st.checkbox("Link the Authorized Dealer (AD) Code of your bank branch with Customs", value=st.session_state.checklist_state["ad_code"])
    
    st.markdown('<h4 style="font-size: 1rem; font-weight: 600; margin-top: 1.5rem; margin-bottom: 0.5rem;">Step 2: Export Registrations (DGFT)</h4>', unsafe_allow_html=True)
    st.session_state.checklist_state["iec_code"] = st.checkbox("Register and obtain Importer-Exporter Code (IEC) online on DGFT portal", value=st.session_state.checklist_state["iec_code"])
    
    # DYNAMIC DOCK SECTION FOR SELECTED PRODUCT
    if dynamic_tasks:
        st.markdown('<h4 style="font-size: 1rem; font-weight: 600; margin-top: 1.5rem; margin-bottom: 0.5rem; color: var(--accent);">Step 2B: Product-Specific Registrations (Required)</h4>', unsafe_allow_html=True)
        if "apeda_cert" in dynamic_tasks:
            st.session_state.checklist_state["apeda_cert"] = st.checkbox(
                "APEDA Registration: Obtain Organic Export Certification and Register-Cum-Membership Certificate (RCMC) from APEDA",
                value=st.session_state.checklist_state["apeda_cert"]
            )
            st.markdown('<p style="font-size:0.8rem; margin: -5px 0 10px 25px; color:var(--text-muted);">Required for Organic food, pulses, honey, and agricultural commodities. Apply via apeda.gov.in</p>', unsafe_allow_html=True)
        elif "cdsco_lic" in dynamic_tasks:
            st.session_state.checklist_state["cdsco_lic"] = st.checkbox(
                "CDSCO Approval: Secure Drug Export License and Certificate of Pharmaceutical Product (CoPP)",
                value=st.session_state.checklist_state["cdsco_lic"]
            )
            st.markdown('<p style="font-size:0.8rem; margin: -5px 0 10px 25px; color:var(--text-muted);">Required for pharma, generic drugs, and biological materials. Apply via cdsco.gov.in</p>', unsafe_allow_html=True)
        elif "epch_membership" in dynamic_tasks:
            st.session_state.checklist_state["epch_membership"] = st.checkbox(
                "EPCH Membership: Apply for RCMC from the Export Promotion Council for Handicrafts (EPCH)",
                value=st.session_state.checklist_state["epch_membership"]
            )
            st.markdown('<p style="font-size:0.8rem; margin: -5px 0 10px 25px; color:var(--text-muted);">Required for claiming export incentives on handmade artifacts, wooden articles, and home decor.</p>', unsafe_allow_html=True)
        elif "aepc_rcmc" in dynamic_tasks:
            st.session_state.checklist_state["aepc_rcmc"] = st.checkbox(
                "AEPC / HEPC Registry: Secure garment & handloom export registration (RCMC)",
                value=st.session_state.checklist_state["aepc_rcmc"]
            )
            st.markdown('<p style="font-size:0.8rem; margin: -5px 0 10px 25px; color:var(--text-muted);">Required for exporting cotton apparel, handloom items, and custom textiles.</p>', unsafe_allow_html=True)
        elif "ayush_lic" in dynamic_tasks:
            st.session_state.checklist_state["ayush_lic"] = st.checkbox(
                "AYUSH Council License: Obtain Free Sale Certificate and register with AYUSHEXCIL",
                value=st.session_state.checklist_state["ayush_lic"]
            )
            st.markdown('<p style="font-size:0.8rem; margin: -5px 0 10px 25px; color:var(--text-muted);">Required for Ayurvedic formulations, herbal supplements, and Siddha/Unani exports.</p>', unsafe_allow_html=True)
        elif "gjepc_rcmc" in dynamic_tasks:
            st.session_state.checklist_state["gjepc_rcmc"] = st.checkbox(
                "GJEPC Registration: Secure RCMC and custom gems/jewellery clearance registration",
                value=st.session_state.checklist_state["gjepc_rcmc"]
            )
            st.markdown('<p style="font-size:0.8rem; margin: -5px 0 10px 25px; color:var(--text-muted);">Required for semi-precious jewellery, cut stones, and gold items. Shipping allowed only via designated ports (Mumbai, Jaipur, Delhi).</p>', unsafe_allow_html=True)

    st.markdown('<h4 style="font-size: 1rem; font-weight: 600; margin-top: 1.5rem; margin-bottom: 0.5rem;">Step 3: Logistics & Customs Selection</h4>', unsafe_allow_html=True)
    col_l1, col_l2 = st.columns(2)
    with col_l1:
        st.markdown('<h5 style="margin: 0 0 0.5rem 0; font-size: 0.85rem; font-weight: 500; color: var(--text-muted);">Route A: Postal Shipping (India Post)</h5>', unsafe_allow_html=True)
        st.session_state.checklist_state["post_register"] = st.checkbox("Register with Department of Posts using IEC & AD Code", value=st.session_state.checklist_state["post_register"])
        st.session_state.checklist_state["dnk_link"] = st.checkbox("Register and link shipments at closest Dak Niryat Kendra (DNK)", value=st.session_state.checklist_state["dnk_link"])
        st.markdown('<p style="font-size:0.8rem; margin: -5px 0 10px 25px; color:var(--text-muted);">Recommended for lightweight items under 35kg via PBE-III.</p>', unsafe_allow_html=True)
        
    with col_l2:
        st.markdown('<h5 style="margin: 0 0 0.5rem 0; font-size: 0.85rem; font-weight: 500; color: var(--text-muted);">Route B: Courier Shipping (Private Couriers)</h5>', unsafe_allow_html=True)
        st.session_state.checklist_state["courier_partner"] = st.checkbox("Contract with an authorized Courier service provider", value=st.session_state.checklist_state["courier_partner"])
        st.session_state.checklist_state["eccs_register"] = st.checkbox("Register on Express Cargo Clearance System (ECCS) for Courier Bills", value=st.session_state.checklist_state["eccs_register"])
        st.markdown('<p style="font-size:0.8rem; margin: -5px 0 10px 25px; color:var(--text-muted);">Recommended for high-frequency or high-value shipping under 10 Lakh INR via CSB-5.</p>', unsafe_allow_html=True)
        
    st.markdown('<h4 style="font-size: 1rem; font-weight: 600; margin-top: 1.5rem; margin-bottom: 0.5rem;">Step 4: Product Catalogue & Onboarding</h4>', unsafe_allow_html=True)
    st.session_state.checklist_state["catalogue"] = st.checkbox("Design visually appealing product catalog with descriptive SEO keywords", value=st.session_state.checklist_state["catalogue"])
    st.session_state.checklist_state["pricing_strategy"] = st.checkbox("Select pricing strategy (e.g. cost-based, price skimming, charm pricing)", value=st.session_state.checklist_state["pricing_strategy"])
    st.session_state.checklist_state["checkout_account"] = st.checkbox("Set up international checkout accounts & payment gateways (OPGSPs)", value=st.session_state.checklist_state["checkout_account"])
    st.session_state.checklist_state["marketplace_onboard"] = st.checkbox("Onboard global e-commerce marketplaces (or setup Social Commerce)", value=st.session_state.checklist_state["marketplace_onboard"])

# ==============================================================================
# TAB 4: MARKET & LEADS FINDER (UPDATED FEATURE)
# ==============================================================================
with tab_leads:
    st.markdown('<h3 style="margin-top: 0; font-size: 1.15rem; font-weight: 600;">🌍 Global Market & Trade Leads Finder</h3>', unsafe_allow_html=True)
    st.markdown("""
    Explore high-potential target countries. Get official Indian diaspora numbers, upcoming sales seasons, 
    and use our B2B buyer lead simulator to generate realistic trade inquiries.
    """, unsafe_allow_html=True)
    
    # Country data
    country_data = {
        "USA": {"diaspora": "4 Million", "events": "New Year, Black Friday, Cyber Monday, Thanksgiving, Christmas, Halloween, Valentines, Mother's/Father's Day, Diwali, Holi"},
        "Canada": {"diaspora": "2 Million", "events": "New Year, Boxing Day, Valentines, Thanksgiving, Christmas, Diwali, Holi"},
        "United Kingdom": {"diaspora": "2 Million", "events": "New Year, Boxing Day, Valentines, Mother's Day, Christmas, Diwali, Holi"},
        "UAE (United Arab Emirates)": {"diaspora": "3 Million", "events": "Eid-al-Fitr, Eid-al-Adha, New Year, Diwali, Christmas"},
        "Saudi Arabia": {"diaspora": "3 Million", "events": "Eid-al-Fitr, Eid-al-Adha, New Year"},
        "Malaysia": {"diaspora": "3 Million", "events": "Chinese New Year, Eid-al-Fitr, Diwali, New Year"},
        "European Union (EU)": {"diaspora": "2.8 Million", "events": "New Year, Valentines, Christmas, Easter, Diwali, Boxing Day"},
        "Australia": {"diaspora": "496,000", "events": "New Year, Boxing Day, Valentines, Father's/Mother's Day, Christmas, Diwali"},
        "South Africa": {"diaspora": "2 Million", "events": "New Year, Valentines, Christmas, Diwali, Eid"},
        "Kuwait": {"diaspora": "1 Million", "events": "Eid-al-Fitr, Eid-al-Adha, New Year, Diwali"},
        "Sri Lanka": {"diaspora": "2 Million", "events": "New Year, Vesak, Diwali, Eid"},
        "Myanmar": {"diaspora": "2 Million", "events": "New Year, Thingyan, Diwali, Eid"}
    }
    
    l_col1, l_col2 = st.columns([4, 6])
    
    with l_col1:
        st.markdown('<h4 style="margin: 0; font-size: 0.95rem; font-weight: 600;">Target Destination</h4>', unsafe_allow_html=True)
        selected_country = st.selectbox("Select Target Country", options=list(country_data.keys()), key="leads_country_sel")
        
        # Display Stats from Handbook
        data = country_data[selected_country]
        st.markdown(f"""
        <div class="custom-card" style="margin-top: 1rem;">
            <h5 style="margin:0 0 0.5rem 0; font-size:0.75rem; text-transform:uppercase; color:var(--text-muted);">Diaspora Statistics (MEA)</h5>
            <div style="font-size:1.5rem; font-weight:700; color:var(--accent);">{data['diaspora']}</div>
            <p style="font-size:0.8rem; color:var(--text-muted); margin-top:0.25rem;">Persons of Indian Origin living in {selected_country}. High affinity for festive, traditional, and authentic Indian products.</p>
        </div>
        
        <div class="custom-card">
            <h5 style="margin:0 0 0.5rem 0; font-size:0.75rem; text-transform:uppercase; color:var(--text-muted);">Major Sales Events & Festivals</h5>
            <div style="font-size:0.9rem; font-weight:600; line-height:1.4;">{data['events']}</div>
            <p style="font-size:0.8rem; color:var(--text-muted); margin-top:0.25rem;">Peak purchase windows where e-commerce sales experience massive volume surges.</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Official Directories Card
        st.markdown(f"""
        <div class="custom-card" style="border-color: var(--green);">
            <h5 style="margin:0 0 0.5rem 0; font-size:0.75rem; text-transform:uppercase; color:var(--green);">🔗 Official Directories for Verified Leads</h5>
            <p style="font-size:0.8rem; line-height:1.4; margin-bottom: 0.75rem;">
                Official government portals to view active trade queries and connect directly with verified international importers.
            </p>
            <ul style="font-size: 0.8rem; margin: 0; padding-left: 1.1rem; line-height:1.5;">
                <li><a href="https://www.trade.gov.in" target="_blank" style="font-weight: 500;">Trade Connect ePlatform</a>: Connect with Indian trade missions abroad.</li>
                <li><a href="https://www.indiantradeportal.in" target="_blank" style="font-weight: 500;">Indian Trade Portal</a>: Browse B2B queries received by Indian embassies.</li>
                <li><a href="https://www.fieo.org" target="_blank" style="font-weight: 500;">FIEO Global Importer Directory</a>: Search verified buyer directories by HS code.</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
        
    with l_col2:
        st.markdown('<h4 style="margin: 0; font-size: 0.95rem; font-weight: 600;">📦 AI Opportunity & Live Buyer Lead Generator</h4>', unsafe_allow_html=True)
        st.write("Enter your product to dynamically generate target market strategies AND simulated live B2B buyer inquiries from importers in that country.")
        
        business_product = st.text_input("What product do you want to export?", placeholder="e.g. Organic Turmeric, Cotton Kurtis, Wooden Toys", key="leads_prod_input")
        
        # Check API Key
        if not st.session_state.api_key:
            st.warning("🔑 Gemini API Key is required to run the AI Lead Generator. Please configure your key in the 'AI Advisor' tab.")
        else:
            c_op, c_le = st.columns(2)
            
            with c_op:
                if st.button("🚀 Analyze Market & Strategy", use_container_width=True):
                    if not business_product.strip():
                        st.error("Please enter a product name first.")
                    else:
                        with st.spinner("Analyzing global market demands..."):
                            try:
                                client = genai.Client(api_key=st.session_state.api_key)
                                prompt = f"""You are an expert global trade researcher.
    Analyze the market opportunity for exporting the following product to the selected target country.

    Product: {business_product}
    Target Country: {selected_country}
    Country Diaspora: {data['diaspora']}
    Country Major Shopping Festivals: {data['events']}

    Provide your answer in a beautifully formatted structure with these exact sections:
    1. 🎯 TARGET CUSTOMER SEGMENTS: Who exactly is buying this product in {selected_country}?
    2. 💡 HIGH-DEMAND NICHES: What variations or packaging styles of this product have the highest margins there?
    3. 📦 E-COMMERCE PLATFORM LEADS: Which local platforms and marketplaces (e.g. Amazon US, Etsy, Noon) are best for this product?
    4. 🚀 MARKETING & FESTIVAL STRATEGY: How to pitch this product during key sales events or Indian festivals?
    5. 🛡️ LOCAL IMPORT COMPLIANCE: Local rules (FDA, CE, labeling, etc.).
    """
                                response = client.models.generate_content(
                                    model='gemini-2.5-flash',
                                    contents=prompt,
                                    config=types.GenerateContentConfig(temperature=0.3)
                                )
                                key = f"strat_{selected_country}_{business_product}"
                                st.session_state.lead_generation_output[key] = response.text
                            except Exception as e:
                                st.error(f"Error: {e}")
                                
            with c_le:
                if st.button("🔥 Simulate Live Buyer Leads", use_container_width=True):
                    if not business_product.strip():
                        st.error("Please enter a product name first.")
                    else:
                        with st.spinner("Simulating live buyer inquiries..."):
                            try:
                                client = genai.Client(api_key=st.session_state.api_key)
                                prompt = f"""You are a B2B trade matching assistant.
    Generate 3 highly realistic, detailed B2B buyer inquiries/trade leads for importing the following product to the selected target country.

    Product: {business_product}
    Target Country: {selected_country}

    For each buyer lead, format it as a clean B2B inquiry card with the following fields:
    - 🏢 Company Name: (A realistic fictitious company name in {selected_country})
    - 👤 Contact Person & Role: (e.g. Sourcing Manager, Procurement Director)
    - 📋 Inquiry Details & Product Specs: (Quality specifications, organic tags, dimensions etc.)
    - 📦 Estimated Order Volume: (Trial order vs target annual volume)
    - 🚢 Shipping Terms & Logistics: (e.g. FOB Mumbai port, CIF, courier delivery)
    - 💬 Buyer Message: (A realistic message outlining their requirements)
    """
                                response = client.models.generate_content(
                                    model='gemini-2.5-flash',
                                    contents=prompt,
                                    config=types.GenerateContentConfig(temperature=0.3)
                                )
                                key = f"leads_{selected_country}_{business_product}"
                                st.session_state.lead_buyer_inquiries[key] = response.text
                            except Exception as e:
                                st.error(f"Error: {e}")
            
            # Display Results
            strat_key = f"strat_{selected_country}_{business_product}"
            leads_key = f"leads_{selected_country}_{business_product}"
            
            if strat_key in st.session_state.lead_generation_output:
                st.markdown("---")
                st.markdown(f'<h4 style="font-size:1.05rem; font-weight:600; color:var(--accent);">📈 Market Opportunity Strategy: {business_product} to {selected_country}</h4>', unsafe_allow_html=True)
                st.write(st.session_state.lead_generation_output[strat_key])
                
            if leads_key in st.session_state.lead_buyer_inquiries:
                st.markdown("---")
                st.markdown(f'<h4 style="font-size:1.05rem; font-weight:600; color:var(--green);">🎯 Simulated Live Importer Leads: {business_product} to {selected_country}</h4>', unsafe_allow_html=True)
                st.write(st.session_state.lead_buyer_inquiries[leads_key])

# ==============================================================================
# TAB 5: RESOURCES & LINKS
# ==============================================================================
with tab_resources:
    st.markdown('<h3 style="margin-top: 0; font-size: 1.15rem; font-weight: 600;">Official Support Toolkit</h3>', unsafe_allow_html=True)
    st.markdown("""
    Here are the official links, emails, and tools extracted directly from the handbook. 
    Use them to complete your registrations and get official support.
    """, unsafe_allow_html=True)
    
    st.markdown('<div class="link-grid">', unsafe_allow_html=True)
    
    # Card 1: DGFT Portal
    st.markdown("""
    <div class="custom-card">
        <span class="badge badge-zinc">REGISTRATION</span>
        <h4 style="margin: 0.5rem 0 0.25rem 0; font-size: 1rem; font-weight: 600;">DGFT Portal</h4>
        <p style="margin: 0 0 1rem 0; font-size: 0.8rem; color: var(--text-muted); line-height: 1.4;">
            The central government agency responsible for issuing Importer-Exporter Codes (IEC) 
            and notifying export policy guidelines.
        </p>
        <a href="https://dgft.gov.in" target="_blank" style="text-decoration: none;">
            <button style="background: var(--accent); color: white; border: none; padding: 0.4rem 0.8rem; border-radius: 6px; font-size: 0.8rem; font-weight: 500; width: 100%; cursor: pointer;">
                Visit DGFT Portal
            </button>
        </a>
    </div>
    """, unsafe_allow_html=True)
    
    # Card 2: GST Services
    st.markdown("""
    <div class="custom-card">
        <span class="badge badge-zinc">TAXATION</span>
        <h4 style="margin: 0.5rem 0 0.25rem 0; font-size: 1rem; font-weight: 600;">GST Portal</h4>
        <p style="margin: 0 0 1rem 0; font-size: 0.8rem; color: var(--text-muted); line-height: 1.4;">
            Register for GSTIN and file for Letters of Undertaking (LUT) to claim tax exemptions or refunds 
            on your exports.
        </p>
        <a href="https://services.gst.gov.in" target="_blank" style="text-decoration: none;">
            <button style="background: var(--accent); color: white; border: none; padding: 0.4rem 0.8rem; border-radius: 6px; font-size: 0.8rem; font-weight: 500; width: 100%; cursor: pointer;">
                Visit GST Services
            </button>
        </a>
    </div>
    """, unsafe_allow_html=True)
    
    # Card 3: Customs & HSN Search (CBIC)
    st.markdown("""
    <div class="custom-card">
        <span class="badge badge-zinc">CUSTOMS</span>
        <h4 style="margin: 0.5rem 0 0.25rem 0; font-size: 1rem; font-weight: 600;">CBIC Customs Portal</h4>
        <p style="margin: 0 0 1rem 0; font-size: 0.8rem; color: var(--text-muted); line-height: 1.4;">
            Central Board of Indirect Taxes and Customs. Look up HSN codes, ITC(HS) tariff classifications, 
            and read circulars.
        </p>
        <a href="https://www.cbic.gov.in" target="_blank" style="text-decoration: none;">
            <button style="background: var(--accent); color: white; border: none; padding: 0.4rem 0.8rem; border-radius: 6px; font-size: 0.8rem; font-weight: 500; width: 100%; cursor: pointer;">
                Visit CBIC Customs
            </button>
        </a>
    </div>
    """, unsafe_allow_html=True)
    
    # Card 4: Express Cargo System
    st.markdown("""
    <div class="custom-card">
        <span class="badge badge-zinc">COURIER ROUTE</span>
        <h4 style="margin: 0.5rem 0 0.25rem 0; font-size: 1rem; font-weight: 600;">ECCS System</h4>
        <p style="margin: 0 0 1rem 0; font-size: 0.8rem; color: var(--text-muted); line-height: 1.4;">
            Express Cargo Clearance System. The official customs portal to file Courier Shipping Bills 
            (CSB-4 or CSB-5) for courier exports.
        </p>
        <a href="https://www.eccscourier.gov.in" target="_blank" style="text-decoration: none;">
            <button style="background: var(--accent); color: white; border: none; padding: 0.4rem 0.8rem; border-radius: 6px; font-size: 0.8rem; font-weight: 500; width: 100%; cursor: pointer;">
                Visit ECCS Portal
            </button>
        </a>
    </div>
    """, unsafe_allow_html=True)
    
    # Card 5: Icegate
    st.markdown("""
    <div class="custom-card">
        <span class="badge badge-zinc">CLEARANCE</span>
        <h4 style="margin: 0.5rem 0 0.25rem 0; font-size: 1rem; font-weight: 600;">ICEGATE</h4>
        <p style="margin: 0 0 1rem 0; font-size: 0.8rem; color: var(--text-muted); line-height: 1.4;">
            Indian Customs Electronic Gateway. Link your AD code, track Shipping Bills, and manage payment 
            refund status.
        </p>
        <a href="https://www.icegate.gov.in" target="_blank" style="text-decoration: none;">
            <button style="background: var(--accent); color: white; border: none; padding: 0.4rem 0.8rem; border-radius: 6px; font-size: 0.8rem; font-weight: 500; width: 100%; cursor: pointer;">
                Visit ICEGATE Portal
            </button>
        </a>
    </div>
    """, unsafe_allow_html=True)
    
    # Card 6: Helpdesk Email
    st.markdown("""
    <div class="custom-card" style="border-color: var(--green);">
        <span class="badge badge-green">SUPPORT HELPLINE</span>
        <h4 style="margin: 0.5rem 0 0.25rem 0; font-size: 1rem; font-weight: 600;">E-Commerce DGFT Support</h4>
        <p style="margin: 0 0 1rem 0; font-size: 0.8rem; color: var(--text-muted); line-height: 1.4;">
            Write here directly for official support, queries, feedback, or grievances regarding e-commerce 
            export procedures.
        </p>
        <a href="mailto:ecommerce-dgft@gov.in" style="text-decoration: none;">
            <button style="background: var(--green); color: white; border: none; padding: 0.4rem 0.8rem; border-radius: 6px; font-size: 0.8rem; font-weight: 500; width: 100%; cursor: pointer;">
                Email ecommerce-dgft@gov.in
            </button>
        </a>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Show address block
    st.markdown("""
    <div class="custom-card" style="margin-top: 1.5rem; background: var(--bg-subtle);">
        <h4 style="margin: 0 0 0.25rem 0; font-size: 0.9rem; font-weight: 600; color: var(--text);">Directorate General of Foreign Trade (HQ)</h4>
        <p style="margin: 0; font-size: 0.8rem; color: var(--text-muted);">
            Vanijya Bhawan, 16, Akbar Road, New Delhi - 110 001
        </p>
    </div>
    """, unsafe_allow_html=True)
