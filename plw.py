import os
import asyncio
from urllib.parse import urljoin
from playwright.async_api import async_playwright

# Configuration
OUTPUT_DIR = "downloads"
MAX_CONCURRENT_DOWNLOADS = 3
MEDIAFIRE_URLS = [
    "https://www.mediafire.com/file/01hee4abnwffh77",
    "http://www.mediafire.com/file/2e3gg0gdzwzju5r",
]

# Ensure output directory exists
if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

semaphore = asyncio.Semaphore(MAX_CONCURRENT_DOWNLOADS)

async def download_file(context, file_url, output_dir):
    async with semaphore:
        page = await context.new_page()
        try:
            print(f"Processing Mediafire Page: {file_url}")
            # Navigate to the Mediafire file page
            await page.goto(file_url, wait_until="domcontentloaded")
            
            # Precise selector based on the provided HTML
            download_btn = await page.query_selector("a#downloadButton.input.popsok, #downloadButton")
            
            if download_btn:
                # Get the direct download URL from the href attribute
                download_url = await download_btn.get_attribute("href")
                
                # Get a fallback filename from the page or URL
                filename = "unknown_file"
                try:
                    name_el = await page.query_selector(".dl-info .filename, .file_name, h1")
                    if name_el:
                        filename = (await name_el.inner_text()).strip().replace(" ", "_")
                except: pass
                
                if download_url and download_url.startswith("http"):
                    print(f"Triggering download from href: {download_url}")
                    try:
                        async with page.expect_download(timeout=60000) as download_info:
                            await page.evaluate(f"window.location.href = '{download_url}'")
                        
                        download = await download_info.value
                        # Use the filename suggested by the server for maximum accuracy
                        final_filename = download.suggested_filename or filename
                        dest_path = os.path.join(output_dir, final_filename)
                        
                        if os.path.exists(dest_path):
                            print(f"Skipping {final_filename} (already exists)")
                        else:
                            await download.save_as(dest_path)
                            print(f"SUCCESS: Saved to {dest_path}")
                    except Exception as de:
                        print(f"Download trigger failed for {file_url}: {de}")
                else:
                    print(f"Direct download link not found in href, falling back to click...")
                    try:
                        async with page.expect_download(timeout=60000) as download_info:
                            await download_btn.click()
                        
                        download = await download_info.value
                        final_filename = download.suggested_filename or filename
                        dest_path = os.path.join(output_dir, final_filename)
                        
                        if os.path.exists(dest_path):
                            print(f"Skipping {final_filename} (already exists)")
                        else:
                            await download.save_as(dest_path)
                            print(f"SUCCESS: Saved to {dest_path}")
                    except Exception as de:
                        print(f"Fallback download trigger failed for {file_url}: {de}")
            else:
                print(f"Could not find download button on {file_url}")
                # Sometimes there's an 'Authorize Download' or 'Verify' page
                if "Verify" in await page.content():
                    print("Verification/Captcha detected. Manual intervention might be needed.")
        
        except Exception as e:
            print(f"Error processing {file_url}: {e}")
        finally:
            await page.close()

async def main():
    if not MEDIAFIRE_URLS:
        print("No URLs provided. Please add Mediafire links to MEDIAFIRE_URLS list.")
        return

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False) # Set headless=False if you want to see the browser
        # Using a mobile-like or standard user agent can sometimes bypass simple bot checks
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        
        tasks = [download_file(context, url, OUTPUT_DIR) for url in MEDIAFIRE_URLS]
        await asyncio.gather(*tasks)
        
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
