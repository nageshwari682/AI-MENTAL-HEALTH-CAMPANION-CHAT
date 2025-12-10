import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'AI.settings')
django.setup()

from django.test import Client
import re

client = Client()
response = client.get('/video-guide/')

print("=" * 80)
print("VIDEO GUIDE PAGE DIAGNOSTIC REPORT")
print("=" * 80)

print(f"\n1. HTTP Status Code: {response.status_code}")
print(f"2. Content Type: {response.get('Content-Type')}")
print(f"3. Content Size: {len(response.content)} bytes")

html = response.content.decode('utf-8')

# Check for iframe issues
print(f"\n✅ iframe Count: {html.count('<iframe')}")
print(f"✅ src attributes: {html.count('src=')}")

# Check for YouTube URLs
youtube_count = html.count('youtube.com/embed')
print(f"✅ YouTube embed URLs: {youtube_count}")

# Check for common errors
error_keywords = ['error', 'Error', 'ERROR', '403', '404', 'Forbidden', 'Not Found']
found_errors = []
for keyword in error_keywords:
    if keyword in html:
        found_errors.append(keyword)

if found_errors:
    print(f"\n⚠️ Potential Error Keywords Found: {found_errors}")
    # Find context around errors
    for keyword in found_errors:
        idx = html.find(keyword)
        if idx != -1:
            context = html[max(0, idx-50):min(len(html), idx+100)]
            print(f"   Context: ...{context}...")
else:
    print(f"\n✅ No error keywords found in HTML")

# Check for incomplete tags
incomplete = html.count('<iframe') - html.count('</iframe>')
print(f"\n✅ iframe tags balance: {incomplete} (should be 0)")

# Extract video IDs
video_ids = re.findall(r'embed/([a-zA-Z0-9_-]+)', html)
print(f"\n✅ Video IDs Found ({len(video_ids)}):")
for i, vid_id in enumerate(video_ids, 1):
    print(f"   {i}. {vid_id}")

# Check for allow attributes
allow_attrs = html.count('allow="')
print(f"\n✅ iframe allow attributes: {allow_attrs}/6")

# Check for allowfullscreen
fullscreen = html.count('allowfullscreen')
print(f"✅ allowfullscreen attributes: {fullscreen}/6")

# Check for loading="lazy"
lazy = html.count('loading="lazy"')
print(f"✅ lazy loading attributes: {lazy}/6")

print("\n" + "=" * 80)

if response.status_code == 200 and youtube_count == 6 and not found_errors:
    print("✅ PAGE APPEARS HEALTHY - No major issues detected")
    print("\nIf you're still seeing errors in the browser:")
    print("   1. Check browser's Developer Console (F12 > Console tab)")
    print("   2. Refresh the page (Ctrl+F5)")
    print("   3. Check if YouTube might be blocked/restricted")
    print("   4. Try different network (some ISPs block YouTube)")
else:
    print("⚠️ ISSUES DETECTED - Review above")

print("=" * 80)
