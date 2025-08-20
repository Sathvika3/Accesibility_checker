import streamlit as st
from core.crawlwr import fetch_html
from core.extractor import extract_page_data
from core.playwrightcrawler import crawl_and_extract
from validator import run_all_rules
from reportgenerator.report_generator import generate_word_report
import asyncio

st.set_page_config(page_title="AI Accessibility Checker", page_icon="✅", layout="centered")
st.title("AI Accessibility Checker")
st.caption("Checks WCAG basics: alt text • control labels • color contrast")

url = st.text_input("Enter website URL", placeholder="https://example.com")

# Choice of crawler
mode = st.radio("Select crawling mode:", ["Static (Fast)", "Dynamic (Playwright)"], index=0)

run = st.button("Run Check", type="primary")
results = None

async def run_playwright(url: str):
    try:
        extracted = await asyncio.to_thread(crawl_and_extract, url)
        return run_all_rules(extracted)
    except Exception as e:
        st.error(f"Error: {e}")
        return None

if run:
    if not url:
        st.error("Please enter a URL.")
    else:
        with st.spinner("Fetching and analyzing page…"):
            if mode == "Static (Fast)":
                html = fetch_html(url)
                extracted = extract_page_data(html)
                results = run_all_rules(extracted)
            else:
                results = asyncio.run(run_playwright(url))

if results:
    st.success("Accessibility check complete.")
    for res in results:
        st.markdown(f"**{res['rule']}** — {'✅ PASSED' if res['passed'] else '❌ FAILED'}")
        st.write(res.get("summary",""))
        failed_items = res.get("failed_items", [])
        if failed_items:
            with st.expander("See failed items"):
                for item in failed_items:
                    st.write(f"- {item}")

    st.divider()
    try:
        doc_bytes = generate_word_report(url, results)
        st.download_button(
            label="Download Word Report (.docx)",
            data=doc_bytes,
            file_name="accessibility_report.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            type="secondary",
            use_container_width=True
        )
    except Exception as e:
        st.error(f"Error generating report: {e}")
