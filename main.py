import requests
import os
import hashlib
from urllib.parse import urlparse
from typing import List, Set

# Global set to track downloaded image hashes to prevent duplicates
downloaded_hashes: Set[str] = set()

def calculate_file_hash(content: bytes) -> str:
    """
    Calculate MD5 hash of file content for duplicate detection.
    
    Args:
        content (bytes): The file content to hash
        
    Returns:
        str: MD5 hash string of the content
    """
    return hashlib.md5(content).hexdigest()

def is_safe_to_download(url: str, response: requests.Response) -> bool:
    """
    Check if it's safe to download the file from the given URL and response.
    
    Args:
        url (str): The URL being downloaded from
        response (requests.Response): The HTTP response object
        
    Returns:
        bool: True if safe to download, False otherwise
    """
    parsed_url = urlparse(url)
    
    # Check for suspicious file extensions
    suspicious_extensions = {'.exe', '.bat', '.cmd', '.sh', '.php', '.js', '.html'}
    file_extension = os.path.splitext(parsed_url.path)[1].lower()
    if file_extension in suspicious_extensions:
        print(f"⚠️  Warning: Suspicious file extension: {file_extension}")
        return False
    
    # Check content type to ensure it's an image
    content_type = response.headers.get('content-type', '').lower()
    if not content_type.startswith('image/'):
        print(f"⚠️  Warning: Content type is not an image: {content_type}")
        return False
    
    # Check content length to prevent downloading huge files
    content_length = response.headers.get('content-length')
    if content_length and int(content_length) > 10 * 1024 * 1024:  # 10MB limit
        print(f"⚠️  Warning: File too large: {content_length} bytes")
        return False
    
    return True

def download_image(url: str, timeout: int = 10) -> bool:
    """
    Download an image from a URL with safety checks.
    
    Args:
        url (str): The URL of the image to download
        timeout (int): Request timeout in seconds
        
    Returns:
        bool: True if download was successful, False otherwise
    """
    try:
        # Set a user-agent to avoid being blocked
        headers = {
            'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        # Make the request with timeout
        response = requests.get(url, headers=headers, timeout=timeout)
        response.raise_for_status()  # Raise exception for bad status codes
        
        # Check if it's safe to download
        if not is_safe_to_download(url, response):
            return False
        
        # Calculate hash to check for duplicates
        content_hash = calculate_file_hash(response.content)
        if content_hash in downloaded_hashes:
            print(f"⏭️  Skipping duplicate image: {url}")
            return True  # Not an error, but we skip downloading
        
        # Extract filename from URL or generate one
        parsed_url = urlparse(url)
        filename = os.path.basename(parsed_url.path)
        
        if not filename:
            # Get file extension from content type if possible
            content_type = response.headers.get('content-type', '')
            extension = '.jpg'  # default
            if 'jpeg' in content_type or 'jpg' in content_type:
                extension = '.jpg'
            elif 'png' in content_type:
                extension = '.png'
            elif 'gif' in content_type:
                extension = '.gif'
            filename = f"downloaded_image{extension}"
        
        # Save the image
        filepath = os.path.join("Fetched_Images", filename)
        
        # Ensure unique filename if file already exists
        counter = 1
        base, ext = os.path.splitext(filepath)
        while os.path.exists(filepath):
            filepath = f"{base}_{counter}{ext}"
            counter += 1
        
        with open(filepath, 'wb') as f:
            f.write(response.content)
        
        # Add hash to our set of downloaded images
        downloaded_hashes.add(content_hash)
        
        print(f"✓ Successfully fetched: {filename}")
        return True
        
    except requests.exceptions.RequestException as e:
        print(f"✗ Connection error for {url}: {e}")
        return False
    except Exception as e:
        print(f"✗ An error occurred for {url}: {e}")
        return False

def get_urls_from_user() -> List[str]:
    """
    Get multiple URLs from user input.
    
    Returns:
        List[str]: List of URLs entered by the user
    """
    print("Enter image URLs (one per line). Press Enter on an empty line to finish:")
    urls = []
    while True:
        url = input().strip()
        if not url:
            break
        urls.append(url)
    return urls

def main():
    """
    Main function to handle multiple image downloads with safety features.
    """
    print("Welcome to the Enhanced Ubuntu Image Fetcher")
    print("A secure tool for mindfully collecting images from the web\n")
    
    # Create directory if it doesn't exist
    os.makedirs("Fetched_Images", exist_ok=True)
    
    # Get multiple URLs from user
    urls = get_urls_from_user()
    
    if not urls:
        print("No URLs provided. Exiting.")
        return
    
    print(f"\nProcessing {len(urls)} URLs...\n")
    
    # Download each image
    success_count = 0
    for i, url in enumerate(urls, 1):
        print(f"[{i}/{len(urls)}] Processing: {url}")
        if download_image(url):
            success_count += 1
    
    # Print summary
    print(f"\nDownload completed: {success_count} successful, {len(urls) - success_count} failed")
    print("Connection strengthened. Community enriched.")

if __name__ == "__main__":
    main()