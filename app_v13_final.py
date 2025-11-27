import streamlit as st
import google.generativeai as genai
from PIL import Image
import re
import datetime
from st_copy_to_clipboard import st_copy_to_clipboard # <--- THƯ VIỆN MỚI

# --- CẤU HÌNH TRANG WEB ---
st.set_page_config(
    page_title="AI Visual Architect (UX V14)",
    page_icon="👑",
    layout="wide"
)

# --- CSS TỐI ƯU ---
st.markdown("""
<style>
    .stTextArea textarea {font-size: 16px !important; font-family: 'Courier New', monospace;}
    div[data-testid="stExpander"] div[role="button"] p {font-size: 16px; font-weight: bold;}
    .stCode {font-size: 14px !important;}
    .reportview-container .main .block-container {max_width: 1400px;}
    /* Tùy chỉnh nút Copy cho đẹp */
    button[kind="secondary"] {border: 1px solid #4CAF50; color: #4CAF50;}
</style>
""", unsafe_allow_html=True)

# --- QUẢN LÝ HISTORY ---
if 'history' not in st.session_state:
    st.session_state.history = []

# --- CẤU HÌNH GEMINI ---
try:
    GEMINI_API_KEY = st.secrets["GEMINI_API_KEY"]
except:
    GEMINI_API_KEY = "AIzaSyDilwYCnOkZdjCt0FM4-fLcAOWcPDlJFiY"

genai.configure(api_key=GEMINI_API_KEY)

# --- NẠP KIẾN THỨC ---
@st.cache_resource
def load_knowledge():
    try:
        return open("full_brain_prompt.txt", "r", encoding="utf-8").read()
    except:
        return ""

knowledge_base = load_knowledge()

# --- HÀM TRÍCH XUẤT THÔNG MINH ---
def extract_content(text, tag):
    pattern = f"<{tag}>(.*?)</{tag}>"
    match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
    if match: return match.group(1).strip()
    
    if tag == "PROMPT":
        code_match = re.search(r"```(?:text|markdown)?(.*?)```", text, re.DOTALL)
        if code_match: return code_match.group(1).strip()
            
    return None

# --- SYSTEM PROMPT (GOD TIER NARRATIVE) ---
def get_system_prompt(is_3d_mode=False):
    if is_3d_mode:
        style_instruction = """
        ### 🎲 3D/CGI MODE:
        Output in **STRUCTURED JSON FORMAT**.
        """
    else:
        style_instruction = """
        ### 📸 PHOTOGRAPHY MODE (GOD TIER NARRATIVE):
        Write **EXTREMELY DETAILED, NARRATIVE PROSE** (150-300 words).
        **MIMIC THIS STYLE:** "A young boy... Shot on ARRI Alexa... Exquisite detail..."
        """

    return f"""
    {knowledge_base}
    ROLE: Elite AI Creative Director.
    GOAL: Generate 3 distinct creative options with MAXIMUM DETAIL.
    {style_instruction}
    OUTPUT FORMAT (STRICT):
    <STRATEGY>...</STRATEGY>
    <PROMPT>...</PROMPT>
    <MOTION>...</MOTION>

    ---
    ### 💎 OPTION 1: THE PERFECTIONIST
    <STRATEGY>...</STRATEGY>
    <PROMPT>...</PROMPT>
    <MOTION>...</MOTION>
    
    (Repeat for Option 2 and 3)
    """

# --- GIAO DIỆN CHÍNH ---
st.title("👑 THE VISUAL ARCHITECT (UX PRO V14)")
st.caption("Chế độ: Đã thêm nút Copy nhanh")

# --- SIDEBAR ---
with st.sidebar:
    st.header("⚙️ Kỹ thuật")
    ar = st.selectbox("Tỉ lệ (--ar):", ["16:9", "21:9", "9:16", "1:1", "4:5", "3:2"])
    stylize = st.slider("--stylize:", 0, 1000, 250)
    weird = st.slider("--weird:", 0, 3000, 0)
    v_ver = st.selectbox("Version:", ["--v 6.1", "--v 6.0", "--nji 6"])
    
    mj_params = f" --ar {ar} --stylize {stylize} --v {v_ver.replace('--v ', '')} "
    if weird > 0: mj_params += f"--weird {weird}"
    
    st.divider()
    st.header("🔐 Brand Vault")
    brand_context = st.text_area("Context:", height=100)

# --- TABS ---
tab_create, tab_reverse, tab_clinic, tab_library = st.tabs(["✨ SÁNG TẠO", "👁️ DỊCH NGƯỢC", "🔧 PROMPT CLINIC", "🗂️ THƯ VIỆN"])

# === TAB 1: SÁNG TẠO ===
with tab_create:
    col1, col2 = st.columns([1, 1])
    with col1:
        user_concept = st.text_area("Ý tưởng (Concept):", height=150)
    with col2:
        style_groups = {
            "📸 Nhiếp ảnh (Narrative)": ["High-End Editorial", "Cinematic Documentary", "Commercial Product", "Surreal Conceptual", "Analog Film"],
            "🎨 3D & CGI (JSON)": ["3D Render (Pixar)", "Unreal Engine 5", "Cyberpunk", "Architectural Viz"],
            "🖌️ Art": ["Dark Fantasy Oil", "Anime", "Watercolor"]
        }
        selected_group = st.selectbox("Nhóm Style:", list(style_groups.keys()))
        flavor = st.selectbox("Style cụ thể:", style_groups[selected_group])
        ref_img = st.file_uploader("Ảnh tham khảo:", type=["jpg", "png", "webp"])

    if st.button("🚀 VIẾT PROMPT CHIẾN LƯỢC", type="primary", use_container_width=True):
        if not user_concept and not ref_img:
            st.warning("Vui lòng nhập liệu!")
        else:
            with st.spinner("Đang viết tiểu thuyết hình ảnh..."):
                is_3d = "3D" in selected_group or "CGI" in selected_group
                sys_p = get_system_prompt(is_3d_mode=is_3d)
                model = genai.GenerativeModel(model_name="gemini-2.0-flash", system_instruction=sys_p)
                
                full_input = f"CONCEPT: {user_concept}\nSTYLE: {flavor}\n"
                if brand_context: full_input += f"BRAND CONTEXT: {brand_context}\n"
                
                msg = [full_input]
                if ref_img:
                    img = Image.open(ref_img)
                    msg.append(img)
                
                response = model.generate_content(msg)
                text = response.text
                
                # Tách Options
                options = text.split("### OPTION")
                if len(options) > 1: options = options[1:]
                
                st.success("✅ Đã xong!")
                st.divider()
                
                c1, c2, c3 = st.columns(3)
                labels = [f"💎 {flavor}", "🎬 DRAMATIST", "🃏 WILDCARD"]
                
                for i, col in enumerate([c1, c2, c3]):
                    with col:
                        if i < len(options):
                            st.subheader(labels[i])
                            opt_content = options[i]

                            # 1. STRATEGY
                            strat = extract_content(opt_content, "STRATEGY")
                            if strat:
                                with st.expander("💡 Tư duy chiến lược"):
                                    st.write(strat)
                            
                            # 2. PROMPT
                            raw_p = extract_content(opt_content, "PROMPT")
                            if not raw_p: # Fallback
                                clean_text = re.sub(r'<[^>]+>', '', opt_content).strip()
                                lines = opt_content.split('\n')
                                raw_p = max(lines, key=len) if lines else "Lỗi."

                            final_p = raw_p + mj_params 
                            
                            # HIỂN THỊ CODE
                            st.code(final_p, language="text")
                            
                            # --- NÚT COPY TO ĐÙNG Ở ĐÂY ---
                            st_copy_to_clipboard(final_p, "📋 SAO CHÉP PROMPT NÀY", key=f"copy_{i}")
                            # ------------------------------
                            
                            # Nút lưu
                            if st.button(f"💾 Lưu vào Library", key=f"save_c_{i}"):
                                st.session_state.history.append({"type": labels[i], "prompt": final_p, "time": datetime.datetime.now().strftime("%H:%M")})
                                st.toast("Đã lưu!")
                            
                            # 3. MOTION
                            vid = extract_content(opt_content, "MOTION")
                            if vid:
                                st.info("🎥 Video: " + vid)

# === TAB 2: DỊCH NGƯỢC ===
with tab_reverse:
    st.info("Reverse Engineering")
    rev_file = st.file_uploader("Tải ảnh mẫu:", type=["jpg", "png", "webp"], key="rev_up")
    if rev_file and st.button("👁️ PHÂN TÍCH"):
        with st.spinner("Đang mổ xẻ..."):
            rev_img = Image.open(rev_file)
            st.image(rev_img, width=300)
            rev_model = genai.GenerativeModel("gemini-2.0-flash", system_instruction="ROLE: Reverse Engineer. TASK: Write EXACT Midjourney prompt. MIMIC THIS STYLE: 'A young boy... Shot on ARRI Alexa...'. Write extremely detailed narrative.")
            res = rev_model.generate_content(["Describe this image for AI generation.", rev_img])
            
            final_rev_p = res.text + mj_params
            st.code(final_rev_p, language="text")
            st_copy_to_clipboard(final_rev_p, "📋 SAO CHÉP PROMPT", key="copy_rev")

# === TAB 3: PROMPT CLINIC ===
with tab_clinic:
    st.info("Sửa prompt hỏng")
    col_err1, col_err2 = st.columns(2)
    with col_err1:
        bad_prompt = st.text_area("Dán Prompt cũ:", height=100)
        error_desc = st.text_input("Vấn đề:")
    with col_err2:
        st.markdown("**AI sẽ sửa:** Ánh sáng, Cấu trúc, Negative prompt.")
        
    if st.button("🔧 SỬA NGAY"):
        if bad_prompt:
            with st.spinner("Đang sửa..."):
                clinic_sys = f"{knowledge_base}\nROLE: AI Doctor. TASK: Fix prompt."
                clinic_model = genai.GenerativeModel("gemini-2.0-flash", system_instruction=clinic_sys)
                res = clinic_model.generate_content(f"BROKEN PROMPT: {bad_prompt}\nERROR: {error_desc}\nFIX IT.")
                st.write(res.text)
                st_copy_to_clipboard(res.text, "📋 SAO CHÉP PHÁC ĐỒ", key="copy_fix")

# === TAB 4: THƯ VIỆN ===
with tab_library:
    st.header("🗂️ Library")
    if st.session_state.history:
        all_text = ""
        for idx, item in enumerate(st.session_state.history):
            st.markdown(f"**[{item['time']}] {item['type']}**")
            st.code(item['prompt'], language="text")
            # Nút copy trong thư viện
            st_copy_to_clipboard(item['prompt'], "📋 Copy", key=f"copy_lib_{idx}")
            all_text += f"{item['prompt']}\n\n"
            st.divider()
        st.download_button("📥 Tải tất cả", all_text, "prompts.txt")
        if st.button("Xóa hết"):
            st.session_state.history = []
            st.rerun()