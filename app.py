import streamlit as st
import plotly.graph_objects as go
from PIL import Image
import datetime
import gspread
from google.oauth2.service_account import Credentials
import textwrap

# --------------------------
# Google Sheets 認証
# --------------------------

# 1. 認証とシートのオープンをひとまとめにしてキャッシュする
@st.cache_resource
def get_spreadsheet_connection():
    # Secretsから認証情報を取得
    creds_info = st.secrets["gcp_service_account"]
    
    # 認証情報の作成
    scope = ["https://www.googleapis.com/auth/spreadsheets"]
    creds = Credentials.from_service_account_info(creds_info, scopes=scope)
    
    # 接続
    gc = gspread.authorize(creds)

    # URLもSecretsから取得
    SPREADSHEET_URL = st.secrets["general"]["spreadsheet_url"]
    sheet = gc.open_by_url(SPREADSHEET_URL).sheet1

    return sheet

# 2. アプリのメイン処理で呼び出す
# ユーザーが入力するたびにこの行を通るが、2回目以降はGoogle APIにはアクセスしない
sheet = get_spreadsheet_connection()

# --------------------------
# Streamlit ページ設定
# --------------------------
st.set_page_config(page_title="QEESI – MCS Assessment", layout="centered")
st.title("QEESI – MCS Risk Assessment")

st.caption(
    "The Quick Environmental Exposure and Sensitivity Inventory (QEESI©) was developed as a screening questionnaire for multiple chemical intolerances (MCI).The instrument has four scales: Symptom Severity, Chemical Intolerances, Other Intolerances,and Life Impact. Each scale contains 10 items, scored from 0 = “not a problem” to 10 = “severe or disabling problem.” A 10-item Masking Index gauges ongoing exposures that may affect individuals’ awareness of their intolerances as well as the intensity of their responses to environmental exposures. "
)

hide_style = """
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    .stAppDeployButton {display:none;}
    [data-testid="stToolbar"] {visibility: hidden;}
    </style>
"""
st.markdown(hide_style, unsafe_allow_html=True)

# --------------------------
# 画像表示
# --------------------------
try:
    image = Image.open('まだ間に合う？2000x700.png')
    st.image(image, width='stretch')
except FileNotFoundError:
    st.warning("Image 'まだ間に合う？2000x700.png' not found.")

# --------------------------
# ユーザープロフィール入力
# --------------------------
st.subheader("👤 Your Profile")
st.markdown("<small>*Fields marked with * are required.</small>", unsafe_allow_html=True) 

name = st.text_input(
    "Account Name (does not need to be your real name; Using the same name allows comparison with past results.)"
)
sex = st.selectbox("Sex*", ["Select", "Male", "Female"])
age = st.slider("Age*", 0, 100, 25, key="age_input")

# --------------------------
# State / Prefecture lists
# --------------------------
country = st.selectbox(
    "Residential Country*", ["Select", "United States", "Japan", "Other"])

us_states = [
    "Alabama", "Alaska", "Arizona", "Arkansas", "California", "Colorado",
    "Connecticut", "Delaware", "Florida", "Georgia", "Hawaii", "Idaho",
    "Illinois", "Indiana", "Iowa", "Kansas", "Kentucky", "Louisiana",
    "Maine", "Maryland", "Massachusetts", "Michigan", "Minnesota",
    "Mississippi", "Missouri", "Montana", "Nebraska", "Nevada",
    "New Hampshire", "New Jersey", "New Mexico", "New York",
    "North Carolina", "North Dakota", "Ohio", "Oklahoma", "Oregon",
    "Pennsylvania", "Rhode Island", "South Carolina", "South Dakota",
    "Tennessee", "Texas", "Utah", "Vermont", "Virginia", "Washington",
    "West Virginia", "Wisconsin", "Wyoming"
]

japan_prefectures = [
    "Hokkaido", "Aomori", "Iwate", "Miyagi", "Akita", "Yamagata", "Fukushima",
    "Ibaraki", "Tochigi", "Gunma", "Saitama", "Chiba", "Tokyo", "Kanagawa",
    "Niigata", "Toyama", "Ishikawa", "Fukui", "Yamanashi", "Nagano",
    "Gifu", "Shizuoka", "Aichi", "Mie", "Shiga", "Kyoto", "Osaka", "Hyogo",
    "Nara", "Wakayama", "Tottori", "Shimane", "Okayama", "Hiroshima",
    "Yamaguchi", "Tokushima", "Kagawa", "Ehime", "Kochi", "Fukuoka",
    "Saga", "Nagasaki", "Kumamoto", "Oita", "Miyazaki", "Kagoshima", "Okinawa"
]

if country == "United States":
    state_input = st.selectbox("Residential State*", ["Select"] + us_states)
elif country == "Japan":
    state_input = st.selectbox("Residential Prefecture*", ["Select"] + japan_prefectures)
elif country == "Other":
    state_input = st.text_input("Residential State / Province*")
else:
    state_input = ""

regi_chara = st.selectbox(
    "Regional characteristics*", ["Select", "Residential area", "Commercial area",
                         "Agricultural area", "Industrial area", 
                         "Rural / mountainous area"])

st.divider()

# --------------------------
# QEESI 質問票
# --------------------------
qeesi_questions = {
    "Chemical Intolerance": [
        "Diesel or gas engine exhaust",
        "Tobacco smoke",
        "Insecticide",
        "Gasoline, for example at a service station while filling the gas tank",
        "Paint or paint thinner",
        "Cleaning products such as disinfectants, bleach, bathroom cleansers or floor cleaners",
        "Certain perfumes, air fresheners or other fragrances",
        "Fresh tar or asphalt",
        "Nailpolish, nailpolish remover, or hairspray",
        "New furnishings such as new carpeting, a new soft plastic shower curtain or the interior of a new car"
    ],
    "Other Intolerance": [
        "Chlorinated tap water",
        "Particular foods, such as candy, pizza, milk, fatty foods, meats, barbecue, onions, garlic, spicy foods, or food additives such as MSG",
        "Unusual cravings, or eating any foods as though you were addicted to them; or feeling ill if you miss a meal",
        "Feeling ill after meals",
        "Caffeine, such as coffee, tea, Snapple, cola drinks, Big Red, Dr. Pepper or Mountain Dew, or chocolate",
        "Feeling ill if you drink or eat less than your usual amount of coffee, tea, caffeinated soda or chocolate, or miss it altogether", 
        "Alcoholic beverages in small amounts such as one beer or a glass of wine",
        "Fabrics, metal jewelry, creams, cosmetics, or other items that touch your skin",
        "Being unable to tolerate or having adverse or allergic reactions to any drugs or medications (such as antibiotics, anesthetics, pain relievers, x-ray contrast dye, vaccines or birth control pills), or to an implant, prosthesis, contraceptive chemical or device, or other medical, surgical or dental material or procedure",
        "Problems with any classical allergic reactions (asthma, nasal symptoms, hives, anaphylaxis or eczema) when exposed to allergens such as: tree, grass or weed pollen, dust, mold, animal dander, insect stings or particular foods"
    ],
    "Symptom Severity": [
        "Problems with your muscles or joints, such as pain, aching, cramping, stiffness or weakness?",
        "Problems with burning or irritation of your eyes, or problems with your airway or breathing, such as feeling short of breath, coughing, or having a lot of mucus, postnasal drainage, or respiratory infections?",
        "Problems with your heart or chest, such as a fast or irregular heart rate, skipped beats, your heart pounding, or chest discomfort?",
        "Problems with your stomach or digestive tract, such as abdominal pain or cramping, abdominal swelling or bloating, nausea, diarrhea, or constipation?",
        "Problems with your ability to think, such as difficulty concentrating or remembering things, feeling spacey, or having trouble making decisions?",
        "Problems with your mood, such as feeling tense or nervous, irritable, depressed, having spells of crying or rage, or loss of motivation to do things that used to interest you?",
        "Problems with balance or coordination, with numbness or tingling in your extremities, or with focusing your eyes?",
        "Problems with your head, such as headaches or a feeling of pressure or fullness in your face or head?",
        "Problems with your skin, such as a rash, hives or dry skin?",
        "Problems with your urinary tract or genitals, such as pelvic pain or frequent or urgent urination? (For women: or discomfort or other problems with your menstrual period?)"
    ],
    "Masking Index": [
        "Do you smoke or dip tobacco once a week or more often?",
        "Do you drink any alcoholic beverages, beer, or wine once a week or more often?",
        "Do you consume any caffeinated beverages once a week or more often?",
        "Do you routinely (once a week or more) use perfume, hairspray, or other scented personal care products?",
        "Has either your home or your workplace been sprayed for insects or fumigated in the past year?",
        "In your current job or hobby, are you routinely (once a week or more) exposed to any chemicals, smoke or fumes?",
        "Other than yourself, does anyone routinely smoke inside your home?",
        "Is either a gas or propane stove used for cooking in your home?",
        "Is a scented fabric softener (liquid or dryer sheet) routinely used in laundering your clothes or bedding?",
        "Do you routinely (once a week or more) take any of the following: steroid pills, such as prednisone; pain medications requiring a prescription; medications for depression, anxiety, or mood disorders; medications for sleep; or recreational or street drugs?"
    ],
    "Life Impact": [
        "Your diet?",
        "Your ability to work or go to school?",
        "How you furnish your home?",
        "Your choice of clothing?",
        "Your ability to travel to other cities or drive a car?",
        "Your choice of personal care products, such as deodorants or makeup?",
        "Your ability to be around others and enjoy social activities, for example, going to meetings, church, restaurants, etc.?",
        "Your choice of hobbies or recreation?",
        "Your relationship with your spouse or family?",
        "Your ability to clean your home, iron, mow the lawn, or perform other routine chores?"
    ]
}

qeesi_descriptions = {
    "Chemical Intolerance": """
The following items ask about your responses to various odors or chemical exposures. Please indicate whether or not these odors or exposures would make you feel sick, for example, you would get a headache, have difficulty thinking, feel weak, have trouble breathing, get an upset stomach, feel dizzy, or something like that. For any exposure that makes you feel sick, on a 0-10 scale rate the severity of your symptoms with that exposure. For exposures that do not bother you, answer “0.” <br>
<span style="font-size:16px; font-weight:bold;">Rate the severity of your symptoms: [0 = not at all a problem] [5 = moderate symptoms] [10 = disabling symptoms]</span>
""",
    "Other Intolerance": """
The following items ask about your responses to a variety of other exposures. As
before, please indicate whether these exposures would make you feel sick. Rate the
severity of your symptoms on a 0-10 scale.<br>
<span style="font-size:16px; font-weight:bold;">Rate the severity of your symptoms: [0 = not at all a problem] [5 = moderate symptoms] [10 = disabling symptoms]</span>
""",
    "Symptom Severity": """
The following questions ask about symptoms you may have experienced commonly.
Rate the severity of your symptoms on a 0-10 scale.<br>
<span style="font-size:16px; font-weight:bold;">Rate the severity of your symptoms: [0 = not at all a problem] [5 = moderate symptoms] [10 = disabling symptoms]</span>
""",
    "Life Impact": """
If you are sensitive to certain chemicals or foods, on a scale of 0-10 rate the degree to which your sensitivities have affected various aspects of your life. If you are not sensitive or if your sensitivities do not affect these aspects of your life, answer “0.”<br>
<span style="font-size:16px; font-weight:bold;">How much have your sensitivities affected: [0 = not at all] [5 = moderately] [10 = severely]</span>
""",
    "Masking Index": """
The following items refer to ongoing exposures you may be having. Circle “0” if the answer is “NO,” or if you don’t know whether you have the exposure. Answer  “Yes” if the answer is “YES,” you do have the exposure.<br>
<span style="font-size:16px; font-weight:bold;">Answer “Yes” or “No” for each item.</span>
"""
}

st.subheader("📋 QEESI")

user_answers = {}

for category, questions in qeesi_questions.items():
    st.markdown(
        f"""
        <div style="background-color:#e6e2ca; padding:8px; border-radius:5px; font-weight:bold; font-size:18px;">
            {category}
        </div>
        """, unsafe_allow_html=True)
    # 説明文表示
    if category in qeesi_descriptions:
        st.markdown(qeesi_descriptions[category], unsafe_allow_html=True)

    # 項番付き質問表示
    for i, q in enumerate(questions, 1):

    # 設問文（番号付き）
        st.markdown(f"**{i}. {q}**", unsafe_allow_html=True)

        if category == "Masking Index":
            ans = st.radio(
                label=f"{category}_{i}",
                options=["No", "Yes"],
                horizontal=True,
                label_visibility="collapsed",
                key=f"{category}_{i}_key"
            )
            user_answers.setdefault(category, []).append(1 if ans == "Yes" else 0)

        else:
            val = st.slider(
                label=f"{category}_{i}",
                min_value=0,
                max_value=10,
                value=0,
                label_visibility="collapsed",
                key=f"{category}_{i}_key"
            )
            user_answers.setdefault(category, []).append(val)

    st.divider()
            
submitted = st.button("Submit and See Results")

# --------------------------
# 送信後処理
# --------------------------
if submitted and not st.session_state.get("submitted", False):
    
    errors = []
    if sex == "Select": errors.append("Sex is required.")
    if not country: errors.append("Country is required.")
    if not state_input: errors.append("State / Province / Prefecture is required.")
    if regi_chara == "Select": errors.append("Residential Area is required.")

    if errors:
        for e in errors:
            st.error(e)
    else:
        st.session_state.submitted = True

        # --------------------------
        # Scores
        # --------------------------
        actual_scores = {k: sum(v) for k, v in user_answers.items()}

        CI = actual_scores.get("Chemical Intolerance", 0)
        SS = actual_scores.get("Symptom Severity", 0)
        MI = actual_scores.get("Masking Index", 0)
        
        # --------------------------
        # 結果タイトル
        # --------------------------
        st.markdown(f"""
        <div style="
            background-color: #d9edf7;
            color: #31708f;
            padding: 10px 15px;
            border-radius: 4px;
            font-size: 20px;
            font-weight: 700;
        ">
        📣 Result of QEESI
        </div>
        """, unsafe_allow_html=True)

        # --------------------------
        # Radar Chart
        # --------------------------
        radar_cats = ["Chemical Intolerance", "Other Intolerance", "Symptom Severity", "Life Impact"]
        values = [actual_scores.get(c,0) for c in radar_cats]

        # Cutoff values by scale
        medium_cutoffs = [20, 12, 20, 12]
        high_cutoffs   = [40, 25, 40, 24]
        # 動的最大値（50以下なら50）
        radar_max = max(50, max(values + high_cutoffs) + 5)

        today_str = datetime.datetime.now().strftime("%Y-%m-%d")
    
        fig = go.Figure()

        # Current score
        fig.add_trace(go.Scatterpolar(
            r=values + [values[0]],
            theta=radar_cats + [radar_cats[0]],
            fill="toself",
            name="Current Score",
            line=dict(color="#1f77b4")
        ))

        # Medium cutoff
        fig.add_trace(go.Scatterpolar(
            r=medium_cutoffs + [medium_cutoffs[0]],
            theta=radar_cats + [radar_cats[0]],
            fill="none",
            name="Medium Range",
            line=dict(color="orange", dash="dot")
        ))

        # High cutoff
        fig.add_trace(go.Scatterpolar(
            r=high_cutoffs + [high_cutoffs[0]],
            theta=radar_cats + [radar_cats[0]],
            fill="none",
            name="High Range",
            line=dict(color="red", dash="dash")
        ))

        fig.update_layout(
            title=dict(
                text=f"QEESI Results for {name} ({today_str})",
                x=0.5,
                xanchor="center",
                font=dict(size=22)  # タイトルサイズ
            ), 
            polar=dict(
                radialaxis=dict(
                    range=[0, radar_max], 
                    tickfont=dict(size=14)  # 目盛り（数値）のサイズ
                ),
                angularaxis=dict(
                    tickfont=dict(size=16)  # 項目名（Chemical Intolerance等）のサイズ
                )
            ), 
            legend=dict(
                font=dict(size=16)  # 凡例のサイズ
            ),
            showlegend=True
        )

        st.plotly_chart(fig)

        # --------------------------
        # スコア表示
        # --------------------------
        st.markdown(f"""
        <div style="font-size: 18px; line-height:1.6;">
        <strong>Chemical Intolerance:</strong> {actual_scores['Chemical Intolerance']}/100<br>
        <strong>Other Intolerance:</strong> {actual_scores['Other Intolerance']}/100<br>
        <strong>Symptom Severity:</strong> {actual_scores['Symptom Severity']}/100<br>
        <strong>Life Impact:</strong> {actual_scores['Life Impact']}/100<br>
        <strong>Masking Index:</strong> {actual_scores['Masking Index']}/10<br>
        </small>""", unsafe_allow_html=True)

    # --------------------------
    # 判定結果
    # --------------------------
    if CI >= 40 and SS >= 40:
        result = "Very Suggestive"
    elif CI < 40 and SS >= 40 and MI >= 4:
        result = "Somewhat Suggestive"
    elif CI >= 40 and SS < 40:
        result = "Problematic"
    else:
        result = "Not Suggestive"

    st.markdown("")

    # Accent colors
    result_colors = {
        "Very Suggestive": "#d62728",
        "Somewhat Suggestive": "#ff7f0e",
        "Problematic": "#9467bd",
        "Not Suggestive": "#2ca02c"
    }
    accent_color = result_colors.get(result, "#1f77b4")

    # Result descriptions（HTMLのみ・インデントなし）
    result_descriptions = {
        "Very Suggestive": (
            "<p><b>Strongly suggestive of Multiple Chemical Sensitivity (MCS).</b></p>"
            "<p>This score indicates a high level of chemical hypersensitivity accompanied by "
            "severe physical symptoms. Daily life and social functioning are likely to be "
            "significantly affected.</p>"
            "<p>At this stage, self-management alone may be insufficient. Consultation with an "
            "MCS-informed healthcare professional and implementation of environmental controls "
            "(identifying and minimizing exposure to triggering substances) are strongly recommended.</p>"
        ),
        "Somewhat Suggestive": (
            "<p><b>Somewhat suggestive of Multiple Chemical Sensitivity (MCS).</b></p>"
            "<p>Although your Chemical Intolerance score is below the primary cutoff, symptom "
            "severity is high. This pattern may reflect <i>masking</i>, where ongoing low-level "
            "exposures obscure awareness of specific triggers.</p>"
            "<p>Re-evaluating daily environmental exposures and their relationship to symptoms "
            "may be beneficial.</p>"
        ),
        "Problematic": (
            "<p><b>Problematic chemical intolerance.</b></p>"
            "<p>You report strong sensitivity to certain substances, though symptoms have not yet "
            "progressed to severe systemic involvement.</p>"
            "<p>Given the elevated Chemical Intolerance score, there is a potential risk of symptom "
            "progression or expansion to additional triggers. Preventive strategies to reduce "
            "chemical exposure should be considered.</p>"
        ),
        "Not Suggestive": (
            "<p><b>Not suggestive of Multiple Chemical Sensitivity (MCS).</b></p>"
            "<p>Based on your responses, there is no clear pattern of chemical hypersensitivity or "
            "related symptom clustering at this time.</p>"
            "<p>This does not exclude the possibility of sensitivities developing or changing "
            "in the future.</p>"
        )
    }

    # 判定結果ボックス（HTMLは1文字列・改行は外側のみ）
    st.markdown(
        f"""<div style="background-color:#f9f9f9;
                        padding:18px;
                        border-left:6px solid {accent_color};
                        margin-top:10px;
                        border-radius:4px;">
                <div style="font-size:22px;
                            font-weight:700;
                            color:{accent_color};
                            margin-bottom:10px;">
                    {result}
                </div>
                <div style="font-size:15px;
                            color:#444;
                            line-height:1.6;">
                    {result_descriptions[result]}
                </div>
            </div>""",
        unsafe_allow_html=True
    )

    st.caption(
        "⚠️ This screening result is not a medical diagnosis and should not replace professional evaluation."
    )


    with st.expander("How is this classification determined?"):
        st.markdown("""
| Chemical Intolerance ≥ 40 | Symptom Severity ≥ 40 | Masking Index        | Result               |
|---------------------------|-----------------------|----------------------|----------------------|
| Yes                       | Yes                   | Any                  | Very Suggestive      |
| No                        | Yes                   | ≥ 4                  | Somewhat Suggestive  |
| Yes                       | No                    | Any                  | Problematic          |
| No                        | Any                   | Any                  | Not Suggestive       |

*Source: Table 2 (see References)*
""")


        # --------------------------
        # Google Sheets 保存
        # --------------------------
        try:
            sheet.append_row([
                datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                name, sex, age, country, state_input, regi_chara,
                *[v for scores in user_answers.values() for v in scores],
                *actual_scores.values(),
                result])
            st.caption("Data was successfully saved.")
        except Exception as e:
            st.error("Failed to save data.")

# -------------------------
# References
# -------------------------
st.markdown("""
**References:**  
1) Miller CS, Prihoda TJ: The Environmental Exposure and Sensitivity Inventory (EESI): a standardized approach for measuring chemical intolerances for research and clinical applications. Toxicology and Industrial Health 15:370-385, 1999.  
2) Miller CS, Prihoda TJ: A controlled comparison of symptoms and chemical intolerances reported by Gulf War veterans, implant recipients and persons with multiple chemical sensitivity. Toxicology and Industrial Health 15:386-397, 1999.  

[QEESI Official PDF](https://aseq-ehaq.ca/wp-content/uploads/2020/07/QEESI-EN.pdf)
""")