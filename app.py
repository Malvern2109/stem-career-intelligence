import streamlit as st
import os
from dotenv import load_dotenv
from supabase import create_client, Client

# 1. Load Secrets
load_dotenv()
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")


# 2. Connect to Database
@st.cache_resource
def init_supabase():
    return create_client(SUPABASE_URL, SUPABASE_KEY)


supabase = init_supabase()

# 3. App Layout
st.set_page_config(page_title="STEM Career Intel", page_icon="🎓")

st.title("🎓 STEM Career Intelligence")
st.write("Real-world technical breakthroughs to boost your university application.")

# 4. Fetch Careers for the Dropdown
try:
    response = supabase.table('careers').select('*').execute()
    careers = response.data

    # Create a dictionary to map Name -> ID
    career_options = {c['title']: c['id'] for c in careers}

    # The Dropdown
    selected_career_name = st.selectbox("Choose a Career Path:", list(career_options.keys()))
    selected_career_id = career_options[selected_career_name]

    # 5. Fetch Evidence for the selected career
    st.divider()
    st.subheader(f"Latest Intelligence: {selected_career_name}")

    evidence_response = supabase.table('evidence_cards') \
        .select('*') \
        .eq('career_id', selected_career_id) \
        .order('created_at', desc=True) \
        .execute()

    cards = evidence_response.data

    if not cards:
        st.info("🤖 No evidence found yet. Run the AI Agent to populate this career!")
    else:
        for card in cards:
            with st.expander(f"📄 {card['title']}", expanded=True):
                # 1. The Core Analysis
                st.markdown(f"**Academic Takeaway:**")
                st.info(card['academic_takeaway'])

                # 2. The University Connection (Improved Display)
                if card.get('university_module'):
                    st.markdown("### 🏛️ Local Degree Path")
                    uni_name = card['university_module']
                    uni_url = card.get('university_url', '#')
                    # Clickable link inside the success box
                    st.success(f"**Recommended Program:** [{uni_name}]({uni_url})")

                st.divider()

                # 3. Footer info with Date
                col1, col2 = st.columns([3, 1])
                with col1:
                    # Clean up the timestamp if it exists
                    date_str = card.get('created_at', '').split('T')[0]
                    st.caption(f"**Source:** {card['citation']} | 📅 {date_str}")
                with col2:
                    st.link_button("Read News", card['url'])

                # Horizontal tags
                if card['syllabus_tags']:
                    st.write("relates to:")
                    st.markdown(" ".join([f"`{tag}`" for tag in card['syllabus_tags']]))

except Exception as e:
    st.error(f"Database Connection Error: {e}")