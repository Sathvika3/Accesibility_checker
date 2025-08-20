# core/playwrightcrawler.py
import asyncio
from typing import Dict, Any, List, Optional
from playwright.async_api import async_playwright

async def _crawl(url: str) -> Dict[str, Any]:
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto(url, wait_until="networkidle")

        # Extract images
        images: List[Dict[str, Optional[str]]] = await page.evaluate("""
            () => Array.from(document.querySelectorAll('img')).map(img => ({
                src: img.getAttribute('src') || '',
                alt: img.getAttribute('alt'),
                role: img.getAttribute('role') || null
            }))
        """)

        # Extract buttons
        buttons: List[Dict[str, Optional[str]]] = await page.evaluate("""
            () => Array.from(document.querySelectorAll('button, [role="button"]')).map(btn => {
                const aria = btn.getAttribute('aria-label');
                const text = (btn.innerText || '').trim();
                return { text, ariaLabel: aria, name: text || aria };
            })
        """)

        # Extract inputs
        inputs: List[Dict[str, Optional[str]]] = await page.evaluate("""
            () => Array.from(document.querySelectorAll('input, textarea, select')).map(inp => {
                const type = inp.getAttribute('type') || inp.tagName.toLowerCase();
                const aria = inp.getAttribute('aria-label');
                const placeholder = inp.getAttribute('placeholder');
                let label = null;
                const id = inp.getAttribute('id');
                if(id){
                    const lab = document.querySelector(`label[for="${id}"]`);
                    if(lab) label = lab.innerText.trim();
                }
                if(!label){
                    const closest = inp.closest('label');
                    if(closest) label = closest.innerText.trim();
                }
                const name = label || aria || placeholder;
                return { type, label, ariaLabel: aria, placeholder, name };
            })
        """)

        # Extract text blocks with computed colors
        text_blocks: List[Dict[str, Optional[str]]] = await page.evaluate("""
            () => {
                function getBG(el){
                    let node = el;
                    while(node){
                        const bg = window.getComputedStyle(node).backgroundColor;
                        if(bg && bg !== 'rgba(0, 0, 0, 0)' && bg !== 'transparent') return bg;
                        node = node.parentElement;
                    }
                    return 'rgb(255,255,255)';
                }
                function isVisible(el){
                    const cs = window.getComputedStyle(el);
                    const rect = el.getBoundingClientRect();
                    return cs.visibility !== 'hidden' && cs.display !== 'none' && rect.width>0 && rect.height>0;
                }
                const blocks = [];
                document.querySelectorAll('p, span, a, li, div, h1,h2,h3,h4,h5,h6').forEach(el => {
                    if(!isVisible(el)) return;
                    const cs = window.getComputedStyle(el);
                    blocks.push({
                        text: (el.innerText||'').trim().slice(0,500),
                        color: cs.color,
                        backgroundColor: getBG(el),
                        fontSize: cs.fontSize,
                        fontWeight: cs.fontWeight
                    });
                });
                return blocks;
            })
        """)

        await browser.close()

        return {
            "url": url,
            "images": images,
            "buttons": buttons,
            "inputs": inputs,
            "texts": text_blocks
        }

def crawl_and_extract(url: str) -> Dict[str, Any]:
    """Run the async crawl from a synchronous Streamlit app."""
    return asyncio.run(_crawl(url))
