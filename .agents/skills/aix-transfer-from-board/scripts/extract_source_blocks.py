#!/usr/bin/env python3.11
"""Extract blocks from Slice boards using Playwright."""

import asyncio
import json
import sys
from pathlib import Path

try:
    from playwright.async_api import async_playwright
except ImportError:
    print("Error: playwright not installed. Install with: pip install playwright")
    sys.exit(1)

PROJECT_ROOT = Path(__file__).resolve().parents[4]
CONFIG_PATH = PROJECT_ROOT / "configs" / "transfer-from-board.config.json"
STATE_PATH = PROJECT_ROOT / "configs" / "transfer-from-board.slice-state.json"


async def extract_blocks_from_board(url: str) -> list[dict]:
    """Extract all blocks from a Slice board."""
    blocks = []
    
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        if not STATE_PATH.is_file():
            raise FileNotFoundError(f"Slice session state not found: {STATE_PATH}")
        context = await browser.new_context(storage_state=str(STATE_PATH))
        page = await context.new_page()
        
        try:
            print(f"Opening board: {url}")
            await page.goto(url, wait_until="networkidle", timeout=30000)
            
            # Wait longer for board content to load
            await page.wait_for_timeout(5000)
            await page.locator('[title="Maximize this area"]').first.wait_for(timeout=10000)
            
            # Find card containers - typically have classes like "card", "note", etc
            # Look for cards with text content
            cards = await page.query_selector_all("[class*='card'], [class*='note'], [class*='item']")
            print(f"Found {len(cards)} potential card elements")
            
            # Find all textareas (actual card content)
            textareas = await page.query_selector_all("textarea")
            print(f"Found {len(textareas)} textarea elements")
            
            # Extract textarea content (these are the actual cards)
            for idx, textarea in enumerate(textareas):
                content = await textarea.input_value()
                
                if content.strip():
                    blocks.append({
                        "type": "textarea",
                        "index": idx,
                        "content": content,
                        "selector": f"textarea[index='{idx}']"
                    })
                    print(f"Card {len(blocks)}: Found {len(content)} characters")
            
            print(f"Total content blocks extracted: {len(blocks)}")
            
        finally:
            await browser.close()
    
    return blocks


async def main():
    """Main function."""
    with CONFIG_PATH.open(encoding="utf-8") as file:
        config = json.load(file)
    if not isinstance(config, dict) or not isinstance(config.get("boards"), list):
        raise ValueError(f"Invalid board configuration: {CONFIG_PATH}")
    boards = [
        (board["name"], board["url"])
        for board in config["boards"]
        if isinstance(board, dict)
        and board.get("enabled") is True
        and isinstance(board.get("name"), str)
        and isinstance(board.get("url"), str)
    ]
    if not boards:
        raise ValueError(f"No enabled boards in configuration: {CONFIG_PATH}")
    
    all_blocks = {}
    
    for board_name, url in boards:
        print(f"\n{'='*60}")
        print(f"Processing {board_name}")
        print(f"{'='*60}")
        
        try:
            blocks = await extract_blocks_from_board(url)
            all_blocks[board_name] = {
                "url": url,
                "blocks": blocks
            }
        except Exception as e:
            print(f"Error processing {board_name}: {e}")
            all_blocks[board_name] = {
                "url": url,
                "blocks": [],
                "error": str(e)
            }
    
    # Output results as JSON for processing by shell script
    print("\n" + "="*60)
    print("EXTRACTION_RESULTS:")
    print("="*60)
    print(json.dumps(all_blocks, indent=2))
    

if __name__ == "__main__":
    asyncio.run(main())
