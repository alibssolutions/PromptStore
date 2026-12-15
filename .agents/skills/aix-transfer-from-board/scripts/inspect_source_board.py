#!/usr/bin/env python3.11
"""Inspect Slice board DOM to find how to edit cards."""

import asyncio
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[4]
STATE_PATH = PROJECT_ROOT / "configs" / "transfer-from-board.slice-state.json"

try:
    from playwright.async_api import async_playwright
except ImportError:
    print("Error: playwright not installed.")
    sys.exit(1)


async def inspect_board_dom(url: str):
    """Inspect the board DOM structure."""
    
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        if not STATE_PATH.is_file():
            raise FileNotFoundError(f"Slice session state not found: {STATE_PATH}")
        context = await browser.new_context(storage_state=str(STATE_PATH))
        page = await context.new_page()
        
        try:
            print(f"Opening board: {url}")
            await page.goto(url, wait_until="networkidle", timeout=30000)
            
            # Wait for board to load
            await page.wait_for_timeout(5000)
            
            # Get the textarea element details
            textarea_html = await page.query_selector("textarea")
            if textarea_html:
                html = await page.evaluate("""() => {
                    const textarea = document.querySelector('textarea');
                    return {
                        id: textarea.id,
                        disabled: textarea.disabled,
                        readonly: textarea.readOnly,
                        className: textarea.className,
                        parent: textarea.parentElement.className,
                        grandparent: textarea.parentElement.parentElement.className,
                        parentHTML: textarea.parentElement.outerHTML.substring(0, 200),
                    };
                }""")
                print("Textarea details:")
                for key, val in html.items():
                    print(f"  {key}: {val}")
            
            # Look for editable elements nearby
            print("\nLooking for clickable/editable elements...")
            editable_info = await page.evaluate("""() => {
                const textareas = document.querySelectorAll('textarea');
                const info = [];
                
                for (const textarea of textareas) {
                    // Look for parent card/container
                    let parent = textarea.parentElement;
                    while (parent && parent.className && !parent.className.includes('card')) {
                        parent = parent.parentElement;
                    }
                    
                    // Look for edit button or clickable area
                    const siblings = Array.from(textarea.parentElement.children);
                    info.push({
                        textareaId: textarea.id,
                        siblings: siblings.length,
                        siblingClasses: siblings.map(s => s.className),
                        parentCardFound: !!parent
                    });
                }
                
                return info;
            }""")
            print(f"Editable info: {editable_info}")
            
            # Try to find a way to enable the textarea
            print("\nSearching for card header or edit button...")
            buttons = await page.evaluate("""() => {
                return Array.from(document.querySelectorAll('button, [role="button"], div[onclick]'))
                    .slice(0, 20)
                    .map(e => ({
                        type: e.tagName,
                        text: e.textContent.substring(0, 50),
                        className: e.className,
                        onclick: !!e.onclick
                    }));
            }""")
            print(f"Found buttons: {len(buttons)}")
            for btn in buttons[:5]:
                print(f"  {btn}")
            
        finally:
            await browser.close()


async def main():
    """Main function."""
    if len(sys.argv) != 2:
        raise SystemExit("Usage: inspect_source_board.py <board-url>")
    url = sys.argv[1]
    await inspect_board_dom(url)


if __name__ == "__main__":
    asyncio.run(main())
