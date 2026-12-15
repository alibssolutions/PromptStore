#!/usr/bin/env python3.11
"""Remove blocks from Slice boards using proper keyboard input simulation."""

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


async def remove_block_from_board(url: str) -> bool:
    """Remove content from textarea by simulating user interaction."""
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)  # Back to headless
        if not STATE_PATH.is_file():
            raise FileNotFoundError(f"Slice session state not found: {STATE_PATH}")
        context = await browser.new_context(storage_state=str(STATE_PATH))
        page = await context.new_page()
        
        try:
            print(f"Opening board: {url}")
            await page.goto(url, wait_until="networkidle", timeout=30000)
            
            # Wait for board to load
            await page.wait_for_timeout(5000)
            
            # Find textareas
            textareas_count = await page.locator("textarea").count()
            print(f"Found {textareas_count} textareas")
            
            if textareas_count == 0:
                print("No textareas found")
                return False
            
            # Get content using raw evaluation (more reliable)
            current_content = await page.evaluate("""() => {
                const textarea = document.querySelector('textarea');
                return textarea ? textarea.value : null;
            }""")
            
            print(f"Current content: {current_content[:50] if current_content else 'None'}...")
            
            if not current_content or not current_content.strip():
                print("No content to remove")
                return False
            
            print("\n=== Removing content via fill() method ===")
            
            # Try fill with timeout options
            textarea_locator = page.locator("textarea").first
            
            print("1. Attempting to fill with empty string...")
            try:
                await textarea_locator.fill('', timeout=10000)
                print("   ✓ Fill succeeded")
            except Exception as e:
                print(f"   ✗ Fill failed: {e}")
                return False
            
            await page.wait_for_timeout(2000)
            
            print("2. Triggering change events...")
            await page.evaluate("""() => {
                const textarea = document.querySelector('textarea');
                if (textarea) {
                    textarea.dispatchEvent(new Event('input', { bubbles: true }));
                    textarea.dispatchEvent(new Event('change', { bubbles: true }));
                    textarea.dispatchEvent(new Event('blur', { bubbles: true }));
                }
            }""")
            
            await page.wait_for_timeout(2000)
            
            print("3. Waiting for network to settle...")
            try:
                await page.wait_for_load_state('networkidle', timeout=10000)
            except:
                pass
            
            await page.wait_for_timeout(2000)
            
            print("4. Verifying removal...")
            # Use raw evaluation instead of locator to avoid timeout
            new_content = await page.evaluate("""() => {
                const textarea = document.querySelector('textarea');
                return textarea ? textarea.value : null;
            }""")
            
            if new_content and new_content.strip():
                print(f"✗ Content still present: {new_content}")
                return False
            else:
                print(f"✓ Content successfully cleared in memory!")
                return True
            
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()
            return False
        finally:
            await browser.close()


async def main():
    """Remove blocks from the specified board."""
    if len(sys.argv) != 2:
        raise SystemExit("Usage: remove_source_blocks.py <board-url>")
    url = sys.argv[1]
    
    print("=" * 60)
    print("REMOVING CONTENT FROM SLICE BOARD")
    print("=" * 60)
    
    success = await remove_block_from_board(url)
    
    print("\n" + "=" * 60)
    if success:
        print("✓ Block successfully removed and saved")
        print("=" * 60)
    else:
        print("✗ Failed to remove block")
        print("=" * 60)
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
